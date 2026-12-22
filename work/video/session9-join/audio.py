"""Builds the soundtrack:  python3 audio.py <original skit .mp4> <voiceover .mp3>

The skit's own sound runs untouched to the cut. Then: a short whoosh into the end card, a soft low hit on the cut,
and the calm voiceover ("Join AI Baithak Session 9, happening on 26th December"), levelled to sit with the skit's voices.
Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt
SRC, VO = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
cut = json.load(open(os.path.join(HERE, "media", "cut.json"))); T0, DUR, VO_AT = cut["t0"], cut["dur"], cut["voAt"]
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)

def read(path, af=None):
    tmp = os.path.join(HERE, "out", "_t.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vn", "-ar", str(SR), "-ac", "2", *(["-af", af] if af else []), "-c:a", "pcm_s16le", tmp], check=True)
    _, x = wf.read(tmp); os.remove(tmp); return x.astype(np.float32) / 32768

n = int(round(DUR * SR)); out = np.zeros((n, 2), np.float32); t = np.arange(n) / SR
skit = read(SRC); k = min(len(skit), int(round(T0 * SR)))
out[:k] = skit[:k]; out[:k] *= np.clip((T0 - t[:k]) / 0.02, 0, 1)[:, None]          # 20 ms ramp at the cut
# voiceover: trim the little silence at each end, gentle high-pass, level it, a touch of room so it is not bone dry
vo = read(VO, "highpass=f=70,loudnorm=I=-13:TP=-1.5:LRA=11")
room = np.zeros_like(vo); 
for d, g in ((0.023, 0.10), (0.041, 0.07), (0.067, 0.045)):
    s = int(d * SR); room[s:] += vo[:-s] * g
vo = vo + room
a = int(round(VO_AT * SR)); m = min(len(vo), n - a); out[a:a + m] += vo[:m]
# whoosh: band-passed noise that rises into the cut;  hit: a short 62 Hz thump on the cut
rng = np.random.default_rng(9)
w0, w1 = T0 - 0.36, T0 + 0.12; i0, i1 = int(w0 * SR), int(w1 * SR); tt = (np.arange(i1 - i0) / SR)
noise = sosfilt(butter(2, [900, 6500], btype="band", fs=SR, output="sos"), rng.standard_normal(i1 - i0)).astype(np.float32)
env = np.where(tt < 0.36, (tt / 0.36) ** 2.4, np.exp(-(tt - 0.36) / 0.035))
out[i0:i1] += (noise * env * 0.085)[:, None]
h0 = int(T0 * SR); th = np.arange(int(0.5 * SR)) / SR
hit = np.sin(2 * np.pi * (62 * th + 30 * (1 - np.exp(-th / 0.03)) * 0.03)) * np.exp(-th / 0.11) * np.clip(th / 0.004, 0, 1)
out[h0:h0 + len(hit)] += (hit * 0.3).astype(np.float32)[:, None]
out *= np.clip((DUR - t) / 0.08, 0, 1)[:, None]
peak = np.abs(out).max()
if peak > 0.94: out *= 0.94 / peak
wf.write(os.path.join(HERE, "out", "audio.wav"), SR, (out * 32767).astype(np.int16))
print("audio %.2fs, peak %.2f" % (n / SR, min(peak, 0.94)))
