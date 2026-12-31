"""Builds the soundtrack:  python3 audio.py <music file>

<music file> is a 34 s instrumental made for this reel with ElevenLabs Music: upbeat dance-pop at exactly 120 BPM,
kicks on the half seconds from 0.0 s. A groove for 14 s, a two-second lift without drums, the full chorus from
16.0 s, last hits at 31.25 s and 31.75 s. It is used as it is, from its start; the reel is cut to it.

Added on top, all soft: a whoosh with each stripe that wipes across, a low thump under "2027" on the drop and
under the end card's "2027", and a short tail after the last hit. Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt, fftconvolve
MUSIC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
cut = json.load(open(os.path.join(HERE, "media", "cut.json"))); DUR = cut["dur"]; FPS = cut["fps"]; B = cut["beat"]
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
g = os.path.join(HERE, "out", "tmp48.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", MUSIC, "-ar", str(SR), "-ac", "2", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "pcm_s16le", g], check=True)
_, x = wf.read(g); os.remove(g); x = x.astype(np.float32) / 32768
m = int(round(DUR * SR)); tt = np.arange(m) / SR; rng = np.random.default_rng(3)
out = np.zeros((m, 2), np.float32); n = min(m, len(x)); out[:n] = x[:n]
def add(t, sig, gain):
    i = max(0, int(round(t * SR))); e = min(m, i + len(sig))
    if i < m: out[i:e] += (sig[:e - i] * gain)[:, None]
def thump(t, gain, f0=88, f1=40, decay=0.3):
    q = np.arange(int(decay * 6 * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-q / 0.06)
    add(t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / decay) * np.clip(q / 0.004, 0, 1), gain)
def whoosh(peak_t, rise=0.2, gain=0.035):
    q = np.arange(int((rise + 0.14) * SR)) / SR
    noise = sosfilt(butter(2, [700, 5500], btype="band", fs=SR, output="sos"), rng.standard_normal(len(q))).astype(np.float32)
    add(peak_t - rise, noise * np.where(q < rise, (q / rise) ** 2.4, np.exp(-(q - rise) / 0.04)), gain)
# the last hit rings out a little instead of stopping dead
hit = cut["hit"] / FPS; last = out[int(hit * SR):int((hit + 0.2) * SR)].copy() * np.linspace(1, 0, int(0.2 * SR))[:, None]
q = np.arange(int(1.2 * SR)) / SR; ir = rng.standard_normal(len(q)).astype(np.float32) * np.exp(-q / 0.28); ir /= np.sqrt((ir ** 2).sum())
tail = np.stack([fftconvolve(last[:, c], ir) for c in (0, 1)], axis=1).astype(np.float32) * 0.45
i = int(hit * SR); e = min(m, i + len(tail)); out[i:e] += tail[:e - i]
wipes = [p["f0"] for p in cut["parts"] if p["f0"] > 0 and (p["f1"] - p["f0"] > 2 * B or p["key"] in ("a4", "b4"))] + [cut["roll"], cut["lines"], cut["end"]]
for f in wipes: whoosh(f / FPS + 0.02)
thump(cut["drop"] / FPS, 0.4, decay=0.4); thump((cut["end"] + B) / FPS, 0.3)
out *= np.clip(tt / 0.02, 0, 1)[:, None]; out *= np.clip((DUR - tt) / 0.3, 0, 1)[:, None]
out *= 0.93 / np.abs(out).max()
wf.write(os.path.join(HERE, "out", "audio.wav"), SR, (out * 32767).astype(np.int16))
print("audio %.2f s; year rolls %.1f s, drop %.1f s, end card %.1f s, last hit %.2f s" % (m / SR, cut["roll"] / FPS, cut["drop"] / FPS, cut["end"] / FPS, hit))
