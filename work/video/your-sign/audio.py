"""Builds the soundtrack:  python3 audio.py <reference dir> <interviews dir>

<reference dir> holds audio.wav (the track taken from the reference reel) and sep/htdemucs/audio/no_vocals.wav
(the same track with voices removed, made with `python3 -m demucs --two-stems vocals`).
The reference has another community's host talking over the two quiet parts. Those parts are replaced with the
voice-free music, and our own attendees' reactions (from the Session 8 interviews) are laid on top.
Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
REF, IV = sys.argv[1], sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
cut = json.load(open(os.path.join(HERE, "media", "cut.json")))
def load(f):
    sr, x = wf.read(f)
    if sr != SR:                                            # the separated stem comes back at 44.1 kHz
        g = os.path.join(HERE, "out", "resampled.wav"); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-ar", str(SR), "-c:a", "pcm_s16le", g], check=True)
        sr, x = wf.read(g); os.remove(g)
    return x.astype(np.float32) / (32768 if x.dtype == np.int16 else 1)
mix = load(os.path.join(REF, "audio.wav")); inst = load(os.path.join(REF, "sep", "htdemucs", "audio", "no_vocals.wav"))
n = int(cut["dur"] * SR); pad = lambda x: np.vstack([x, np.zeros((max(0, n - len(x)), 2), np.float32)])[:n]
mix, inst = pad(mix), pad(inst)
t = np.arange(n) / SR
def window(a, b, f=0.04):                                   # 1 inside [a, b], 40 ms ramps
    return np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)
# where the other host talks: (start, end, second where the reference had already ducked the music, second our voice starts)
out = mix.copy()
for a, b, voice_at in ((19.36, 25.70, 19.94), (30.36, 33.46, 30.44)):
    w = window(a, b)[:, None]
    g = np.where(t < voice_at, 2.6, 1.15)                   # the beat keeps its level until the voice comes in, then sits under it
    g = np.where(t > b - 0.5, 1.15 + (t - (b - 0.5)) / 0.5 * 1.2, g)[:, None]      # and rises back into the drop
    out = out * (1 - w) + inst * g * w
# attendee voices
tmp = os.path.join(HERE, "out", "voice"); os.makedirs(tmp, exist_ok=True)
for s in cut["shots"]:
    if "voice" not in s: continue
    src, a, b, at = s["voice"]; f = os.path.join(tmp, "%02d.wav" % s["i"])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", os.path.join(IV, src[2:] + ".mp4"), "-vn", "-ac", "2", "-ar", str(SR),
                    "-af", "highpass=f=85,afftdn=nr=10,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=4,loudnorm=I=-13.5:TP=-1.5:LRA=7,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.06" % (b - a - 0.06), f], check=True)
    v = load(f); i = int(at * SR); v = v[:max(0, n - i)]; out[i:i + len(v)] += v
out[t > 43.6] *= np.clip((44.4 - t[t > 43.6]) / 0.8, 0, 1)[:, None]
peak = np.abs(out).max(); out = out / max(1.0, peak / 0.97)
wf.write(os.path.join(HERE, "out", "audio.wav"), SR, (out * 32767).astype(np.int16))
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
print("peak %.2f" % peak, " ".join("%d-%d:%.0f" % (a, b, db(out[a * SR:b * SR])) for a, b in ((0, 8), (9, 19), (20, 25), (26, 30), (31, 33), (34, 40), (41, 43))))
