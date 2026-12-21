"""Builds the soundtrack:  python3 audio.py <reference dir>

<reference dir> holds audio.wav (the 120 BPM track taken from the earlier reference reel) and
sep/htdemucs/audio/no_vocals.wav (the same track with voices removed, made with demucs). That reference has
another community's host talking over its two quiet parts, so wherever he speaks the voice-free music is used.

The track is shortened to fit this reel: it starts 2.44 s in (6 s of sung intro are enough for the phone hook),
and the first quiet part (19.94-25.94) is cut out, joining the first drop straight to the second on the beat.
Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
REF = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
cut = json.load(open(os.path.join(HERE, "media", "cut.json")))
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
def load(f):
    g = os.path.join(HERE, "out", "tmp48.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", g], check=True)
    sr, x = wf.read(g); os.remove(g)
    return x.astype(np.float32) / 32768
mix = load(os.path.join(REF, "audio.wav")); inst = load(os.path.join(REF, "sep", "htdemucs", "audio", "no_vocals.wav"))
n = min(len(mix), len(inst)); mix, inst = mix[:n], inst[:n]; t = np.arange(n) / SR
def window(a, b, f=0.04): return np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)
clean = mix.copy()
for a, b in ((19.36, 25.70), (30.36, 33.46)):               # where the other host talks: voice-free music, lifted back to the level of the drops
    w = window(a, b)[:, None]; clean = clean * (1 - w) + inst * GAIN * w if (GAIN := 2.6) else clean
A0, J0, J1 = 2.44, 19.94, 25.94                              # start, and the two sides of the join (all on beats)
X = int(0.012 * SR)                                          # 12 ms crossfade at the join
p1 = clean[int(A0 * SR):int(J0 * SR)].copy(); p2 = clean[int(J1 * SR) - X:].copy()
r = np.linspace(0, 1, X)[:, None]
p1[-X:] = p1[-X:] * np.cos(r * np.pi / 2) + p2[:X] * np.sin(r * np.pi / 2)
out = np.vstack([p1, p2[X:]])
m = int(cut["dur"] * SR); out = np.vstack([out, np.zeros((max(0, m - len(out)), 2), np.float32)])[:m]
tt = np.arange(m) / SR
out *= np.clip(tt / 0.08, 0, 1)[:, None]                     # the track starts mid-phrase: a short fade in
out *= np.clip((cut["dur"] - tt) / 0.5, 0, 1)[:, None]
raw = os.path.join(HERE, "out", "raw.wav"); wf.write(raw, SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), "-c:a", "pcm_s16le", os.path.join(HERE, "out", "audio.wav")], check=True)
os.remove(raw)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
print("length %.2f s; level per part (dB):" % (m / SR), " ".join("%s %.0f" % (k, db(out[int(a * SR):int(b * SR)])) for k, a, b in (("intro", 0, 6), ("drop1", 6, 17.5), ("drop2", 17.5, 22), ("thin", 22, 25.5), ("drop3", 25.5, 32.5), ("tail", 33.2, 36))))
