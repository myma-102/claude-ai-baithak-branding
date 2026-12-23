"""Builds the soundtrack:  python3 audio.py <original skit .mp4> <voiceover .mp3> <music stem .wav>

  the skit's own sound, untouched, up to the end card
  a quiet music bed underneath (the instrumental stem of the "50 strangers" track, no vocals): its busy part sits
    far under the voices, and its second drop starts exactly where the poster lands
  whooshes on the two new transitions and into the end card, a soft low hit on each punch-in
  the calm voiceover over the poster
Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt
SRC, VO, BED = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
cut = json.load(open(os.path.join(HERE, "media", "cut.json"))); T0, DUR, VO_AT = cut["t0"], cut["dur"], cut["voAt"]
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)

def read(path, af=None, ss=None):
    tmp = os.path.join(HERE, "out", "_t.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *(["-ss", str(ss)] if ss else []), "-i", path, "-vn", "-ar", str(SR), "-ac", "2", *(["-af", af] if af else []), "-c:a", "pcm_s16le", tmp], check=True)
    _, x = wf.read(tmp); os.remove(tmp); return x.astype(np.float32) / 32768

n = int(round(DUR * SR)); out = np.zeros((n, 2), np.float32); t = np.arange(n) / SR
db = lambda d: 10 ** (d / 20)

# 1. the skit
skit = read(SRC); k = min(len(skit), int(round(T0 * SR)))
out[:k] = skit[:k]; out[:k] *= np.clip((T0 - t[:k]) / 0.02, 0, 1)[:, None]

# 2. music bed: track time 25.94 s (second drop) lands on T0
DROP2 = 25.94; bed = read(BED, ss=round(DROP2 - T0, 3))[:n]
#    level over time (dB), eased between points: busy part under the dialogue, quiet part under the answer, drop under the voiceover
VE = VO_AT + cut["voLen"]                         # where the voiceover ends
pts = [(0, -13.5), (7.6, -13.5), (8.2, -7), (T0 - 0.25, -7), (T0, -8.5), (VE - 0.3, -8.5), (VE + 0.2, -4), (DUR, -4)]
g = np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
bed = bed * db(g[:len(bed)])[:, None]
bed *= np.clip(t[:len(bed)] / 0.12, 0, 1)[:, None]
out[:len(bed)] += bed

# 3. voiceover: gentle high-pass, levelled, a touch of room so it is not bone dry
vo = read(VO, "atempo=%s,highpass=f=70,loudnorm=I=-13:TP=-1.5:LRA=11" % cut["voSpeed"])     # a little faster, same pitch
room = np.zeros_like(vo)
for d, gg in ((0.023, 0.10), (0.041, 0.07), (0.067, 0.045)):
    s = int(d * SR); room[s:] += vo[:-s] * gg
vo = vo + room
a = int(round(VO_AT * SR)); m = min(len(vo), n - a); out[a:a + m] += vo[:m]

# 4. effects
rng = np.random.default_rng(9)
def whoosh(peak_t, rise=0.3, gain=0.07, lo=900, hi=6500):
    i0, i1 = int((peak_t - rise) * SR), int((peak_t + 0.14) * SR); tt = np.arange(i1 - i0) / SR
    noise = sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), rng.standard_normal(i1 - i0)).astype(np.float32)
    env = np.where(tt < rise, (tt / rise) ** 2.4, np.exp(-(tt - rise) / 0.04))
    out[i0:i1] += (noise * env * gain)[:, None]
def hit(at, gain=0.24, f=62):
    h0 = int(at * SR); th = np.arange(int(0.5 * SR)) / SR
    h = np.sin(2 * np.pi * (f * th + 30 * (1 - np.exp(-th / 0.03)) * 0.03)) * np.exp(-th / 0.11) * np.clip(th / 0.004, 0, 1)
    e = min(n, h0 + len(h)); out[h0:e] += (h[:e - h0] * gain).astype(np.float32)[:, None]
whoosh(36 / 30, gain=0.05)                    # whip from the group shot (the skit has its own swish here too)
whoosh(210 / 30, rise=0.22, gain=0.075); hit(210 / 30, 0.2)     # title card thrown forward into the answer
for a_, b_ in cut["punch"]: hit(a_, 0.17, 70)
whoosh(T0 + 0.12, rise=0.34, gain=0.085, lo=700); hit(T0 + 0.3, 0.26)   # last frame flies past, poster lands

out *= np.clip((DUR - t) / 0.5, 0, 1)[:, None]
peak = np.abs(out).max()
if peak > 0.94: out *= 0.94 / peak
wf.write(os.path.join(HERE, "out", "audio.wav"), SR, (out * 32767).astype(np.int16))
print("audio %.2fs, peak %.2f" % (n / SR, min(peak, 0.94)))
