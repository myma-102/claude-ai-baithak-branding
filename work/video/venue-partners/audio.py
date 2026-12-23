"""Builds the soundtrack:  python3 audio.py <reference dir>

<reference dir> holds audio.wav (the 120 BPM track from an earlier reference reel the organiser supplied) and
sep/htdemucs/audio/no_vocals.wav (the same track with voices removed, made with demucs). That reference has another
community's host talking over its two quiet parts, so wherever he speaks the voice-free music is used.
The track is used from 4.44 s, which puts a beat on every half second of the reel:
  0.0  quiet build (hook)        4.0  first drop (venues 1-4)     15.5 quiet (Colabs)      21.5 second drop (venues 6-7)
  26.0 quiet (SZABIST)           29.5 third drop (list, 09, 10)   37.2 final hit (the ask)
A soft whoosh is added on each change of venue. Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt
REF = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; START = 4.44
cut = json.load(open(os.path.join(HERE, "media", "cut.json"))); DUR = cut["dur"]; FPS = cut["fps"]
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
def load(f):
    g = os.path.join(HERE, "out", "tmp48.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", g], check=True)
    sr, x = wf.read(g); os.remove(g)
    return x.astype(np.float32) / 32768
mix = load(os.path.join(REF, "audio.wav")); inst = load(os.path.join(REF, "sep", "htdemucs", "audio", "no_vocals.wav"))
n = min(len(mix), len(inst)); mix, inst = mix[:n], inst[:n]; t = np.arange(n) / SR
clean = mix.copy()
for a, b in ((19.36, 25.70), (30.36, 33.46)):               # where the other host talks: voice-free music, lifted back to the level of the drops
    w = (np.clip((t - a) / 0.04, 0, 1) * np.clip((b - t) / 0.04, 0, 1))[:, None]; clean = clean * (1 - w) + inst * 2.6 * w
m = int(round(DUR * SR)); a0 = int(round(START * SR)); out = np.zeros((m, 2), np.float32)
seg = clean[a0:a0 + m]; out[:len(seg)] = seg
tt = np.arange(m) / SR
out *= np.clip(tt / 0.06, 0, 1)[:, None]
rng = np.random.default_rng(4)
def whoosh(peak_t, rise=0.24, gain=0.05):
    i0, i1 = max(0, int((peak_t - rise) * SR)), int((peak_t + 0.14) * SR); x = np.arange(i1 - i0) / SR
    noise = sosfilt(butter(2, [800, 6000], btype="band", fs=SR, output="sos"), rng.standard_normal(i1 - i0)).astype(np.float32)
    env = np.where(x < rise, (x / rise) ** 2.4, np.exp(-(x - rise) / 0.04))
    out[i0:i1] += (noise * env * gain)[:, None]
for v in cut["venues"]: whoosh(v["f0"] / FPS + 0.03)
whoosh(cut["wall"][0] / FPS + 0.05, gain=0.06)
out *= np.clip((DUR - tt) / 0.6, 0, 1)[:, None]
raw = os.path.join(HERE, "out", "raw.wav"); wf.write(raw, SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), "-c:a", "pcm_s16le", os.path.join(HERE, "out", "audio.wav")], check=True)
os.remove(raw)
print("audio %.2f s" % (m / SR))
