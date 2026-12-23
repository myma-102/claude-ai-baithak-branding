"""Builds the soundtrack:  python3 audio.py <music file> <voiceover file>

<voiceover file> is one take of the whole script (ElevenLabs, voice "Aakif"). cut.py lists where each sentence sits
in the take and where it is spoken in the reel; each is lifted out and placed there.

<music file> is a 42 s instrumental made for this reel with ElevenLabs Music: funk-pop at exactly 120 BPM, a light
16 s opening, then the full groove, a two-bar pattern, to 40 s. It is used from 10.02 s, which puts its beats on the
half seconds and the full groove on the door opening at 6.0 s, and is extended by repeating whole bars of the groove:
10.02-36.02, then 20.02-36.02, then 28.02 to its end, which lands on the end card's stamp. The music sits well under
the voice and comes up where nobody is speaking; the final chord is given a short tail.
A soft whoosh is added on each change of venue. Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt, fftconvolve
MUSIC, VOICE = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
PHASE = 0.018                         # the track's beats fall 18 ms after the half seconds
PIECES = [(10 + PHASE, 36 + PHASE), (20 + PHASE, 36 + PHASE), (28 + PHASE, 40 + PHASE)]
cut = json.load(open(os.path.join(HERE, "media", "cut.json"))); DUR = cut["dur"]; FPS = cut["fps"]
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
def load(f, af=None):
    g = os.path.join(HERE, "out", "tmp48.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-ar", str(SR), "-ac", "2", *(["-af", af] if af else []), "-c:a", "pcm_s16le", g], check=True)
    _, x = wf.read(g); os.remove(g); return x.astype(np.float32) / 32768
m = int(round(DUR * SR)); tt = np.arange(m) / SR; rng = np.random.default_rng(4)

# ---- music
x = load(MUSIC, "loudnorm=I=-14:TP=-1.5:LRA=11")
X = int(0.012 * SR); r = np.linspace(0, 1, X)[:, None]       # 12 ms equal-power crossfade at each join
piece = lambda a, b: x[int(round(a * SR)) - X:int(round(b * SR))]
music = piece(*PIECES[0])[X:].copy()
for a, b in PIECES[1:]:
    p = piece(a, b); music[-X:] = music[-X:] * np.cos(r * np.pi / 2) + p[:X] * np.sin(r * np.pi / 2); music = np.vstack([music, p[X:]])
stop = len(music) / SR
ir = rng.standard_normal(int(1.6 * SR)).astype(np.float32) * np.exp(-np.arange(int(1.6 * SR)) / (0.32 * SR)); ir /= np.sqrt((ir ** 2).sum())
last = music[-int(0.5 * SR):] * np.linspace(0, 1, int(0.5 * SR))[:, None]
tail = np.stack([fftconvolve(last[:, c], ir) for c in (0, 1)], axis=1).astype(np.float32) * 0.5
bed = np.zeros((m, 2), np.float32); bed[:min(m, len(music))] = music[:m]
t0 = len(music) - len(last); e = min(m, t0 + len(tail)); bed[t0:e] += tail[:e - t0]

# ---- voice
v = load(VOICE, "highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=11")
voice = np.zeros((m, 2), np.float32); talking = np.zeros(m, np.float32); F = int(0.012 * SR)
for s in cut["vo"]:
    a, b = int((s["a0"] - 0.04) * SR), int((s["a1"] + 0.1) * SR); seg = v[a:b].copy()
    seg[:F] *= np.linspace(0, 1, F)[:, None]; seg[-F:] *= np.linspace(1, 0, F)[:, None]
    i = int((s["t"] - 0.04) * SR); e = min(m, i + len(seg)); voice[i:e] += seg[:e - i]; talking[max(0, i - int(0.1 * SR)):min(m, e + int(0.12 * SR))] = 1
# the music ducks under the voice: smoothed so it never jumps (about 0.15 s down, 0.35 s back up)
k = int(0.3 * SR); smooth = np.convolve(talking, np.hanning(k) / np.hanning(k).sum(), mode="same")
gain = 10 ** ((-3.0 - 9.5 * smooth) / 20)                      # -3 dB in the gaps, -12.5 dB under speech
bed *= gain[:, None]

out = bed + voice
def whoosh(peak_t, rise=0.24, g=0.03):
    i0, i1 = max(0, int((peak_t - rise) * SR)), int((peak_t + 0.14) * SR); q = np.arange(i1 - i0) / SR
    noise = sosfilt(butter(2, [800, 6000], btype="band", fs=SR, output="sos"), rng.standard_normal(i1 - i0)).astype(np.float32)
    env = np.where(q < rise, (q / rise) ** 2.4, np.exp(-(q - rise) / 0.04))
    out[i0:i1] += (noise * env * g)[:, None]
for V in cut["venues"]: whoosh(V["f0"] / FPS + 0.03)
whoosh(cut["wall"][0] / FPS + 0.05)
out *= np.clip(tt / 0.05, 0, 1)[:, None]; out *= np.clip((DUR - tt) / 0.4, 0, 1)[:, None]
peak = np.abs(out).max(); out *= 0.93 / peak                 # bring the whole mix up to full level (about -14.5 LUFS)
wf.write(os.path.join(HERE, "out", "audio.wav"), SR, (out * 32767).astype(np.int16))
print("audio %.2f s, music stops at %.2f s, stamp at %.2f s, peak %.2f" % (m / SR, stop, cut["hit"] / FPS, 0.93))
