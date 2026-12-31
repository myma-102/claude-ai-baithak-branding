"""Builds the soundtrack:  python3 audio.py <music file>

<music file> is a 42 s instrumental made for this reel with ElevenLabs Music: 100 BPM; three big hits with quiet
pulses between them (at about 1.2 s, 10.8 s and 18.0 s), then the full, bright section from 20.4 s to 39.6 s and a
fade. Its beats fall 0.03 s after the 0.6 s grid, so it is used from 0.03 s: the hits then land on the first shot,
the last figure of 2026 and "2027".

Added on top, all soft: a clock tick on each count of the countdown (quicker in the last second), a rising breath
of noise into the hit, a low boom under "2027", a soft whoosh on each change of line in the second half, and a low
thump under the end card's "2027". Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt, fftconvolve
MUSIC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; PHASE = 0.03
cut = json.load(open(os.path.join(HERE, "media", "cut.json"))); DUR = cut["dur"]; FPS = cut["fps"]; B = cut["beat"] / FPS
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
g = os.path.join(HERE, "out", "tmp48.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(PHASE), "-i", MUSIC, "-ar", str(SR), "-ac", "2", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "pcm_s16le", g], check=True)
_, x = wf.read(g); os.remove(g); x = x.astype(np.float32) / 32768
m = int(round(DUR * SR)); tt = np.arange(m) / SR; rng = np.random.default_rng(11)
out = np.zeros((m, 2), np.float32); n = min(m, len(x)); out[:n] = x[:n]
band = lambda lo, hi, sig: sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), sig).astype(np.float32)
low = lambda hi, sig: sosfilt(butter(2, hi, btype="low", fs=SR, output="sos"), sig).astype(np.float32)
def add(t, sig, gain):
    i = int(round(t * SR)); e = min(m, i + len(sig))
    if i < m: out[i:e] += (sig[:e - i] * gain)[:, None]
def tick(t, gain, pitch=1.0):
    q = np.arange(int(0.09 * SR)) / SR                                    # a wooden click: a short burst of mid noise and a small knock
    add(t, band(1400 * pitch, 3600 * pitch, rng.standard_normal(len(q))) * np.exp(-q / 0.012) + 0.6 * np.sin(2 * np.pi * 620 * pitch * q) * np.exp(-q / 0.02), gain)
def thump(t, gain, f0=82, f1=46, decay=0.16):
    q = np.arange(int(decay * 6 * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-q / 0.06)
    add(t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / decay) * np.clip(q / 0.004, 0, 1), gain)
def whoosh(peak_t, rise=0.24, gain=0.03):
    q = np.arange(int((rise + 0.14) * SR)) / SR
    add(peak_t - rise, band(800, 6000, rng.standard_normal(len(q))) * np.where(q < rise, (q / rise) ** 2.4, np.exp(-(q - rise) / 0.04)), gain)

c0, boom, anthem, end = cut["count"][0] / FPS, cut["boom"] / FPS, cut["anthem"] / FPS, cut["end"] / FPS
for k in range(5):                                                        # 5 4 3 2 1: a tick and a low knock on each, a lighter tick between
    tick(c0 + 2 * B * k, 0.2); thump(c0 + 2 * B * k, 0.3)
    if k < 4: tick(c0 + 2 * B * k + B, 0.1, 1.25)
for dt, gn in ((B / 2, 0.11), (B, 0.13), (B * 1.25, 0.14), (B * 1.5, 0.15), (B * 1.7, 0.16)): tick(c0 + 8 * B + dt, gn, 1.25)   # the last second runs faster
r0 = boom - 1.9; q = np.arange(int(1.82 * SR)) / SR                       # breath in before the hit, stopped just short of it
add(r0, band(500, 5000, rng.standard_normal(len(q))) * (q / 1.82) ** 2.6 * np.clip((1.82 - q) / 0.02, 0, 1), 0.05)
thump(boom, 0.55, f0=90, f1=36, decay=0.5)                                # the boom: a low drop and a soft burst with a tail
q = np.arange(int(1.6 * SR)) / SR; ir = rng.standard_normal(len(q)).astype(np.float32) * np.exp(-q / 0.4)
hit = low(1400, rng.standard_normal(int(0.3 * SR))) * np.exp(-np.arange(int(0.3 * SR)) / SR / 0.07)
add(boom, fftconvolve(hit, ir / np.sqrt((ir ** 2).sum())).astype(np.float32), 0.5)
whoosh(cut["start"] / FPS + 0.02, gain=0.035); whoosh(anthem + 0.02, rise=0.35, gain=0.05)
for p in cut["parts"]:
    if p["kind"] == "more" and p["f0"] / FPS > anthem: whoosh(p["f0"] / FPS + 0.03)
whoosh(end + 0.05); thump(end + B, 0.4, f0=85, f1=40, decay=0.35)
out *= np.clip(tt / 0.03, 0, 1)[:, None]; out *= np.clip((DUR - tt) / 0.5, 0, 1)[:, None]
out *= 0.93 / np.abs(out).max()
wf.write(os.path.join(HERE, "out", "audio.wav"), SR, (out * 32767).astype(np.int16))
print("audio %.2f s; countdown from %.1f s, boom %.1f s, full section %.1f s, end card %.1f s" % (m / SR, c0, boom, anthem, end))
