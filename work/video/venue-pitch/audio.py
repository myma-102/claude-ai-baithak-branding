"""Builds the soundtrack for the track named in media/cut.json:  python3 audio.py <reference dir>

strangers  <reference dir> holds audio.wav (the 120 BPM track from the earlier reference reel) and
           sep/htdemucs/audio/no_vocals.wav (the same track with voices removed, made with demucs). That reference
           has another community's host talking over its two quiet parts, so wherever he speaks the voice-free
           music is used. The track starts 2.44 s in and its first quiet part (19.94-25.94) is cut out, joining
           the first drop straight to the second on the beat.
loop127    <reference dir> holds audio.wav, the sound of the Instagram reel the organiser sent: 9.5 s of music
           (what follows in that file is the Instagram end-card sound, left out). Its 16-beat phrase
           (0.115-7.661 s) repeats cleanly, so the soundtrack is that phrase from its beat 4, then looped.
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
mix = load(os.path.join(REF, "audio.wav"))
X = int(0.012 * SR); r = np.linspace(0, 1, X)[:, None]       # 12 ms equal-power crossfade at every join
def join(parts):                                             # each part carries X samples of pre-roll, which the fade uses
    out = parts[0][X:].copy()
    for p in parts[1:]:
        out[-X:] = out[-X:] * np.cos(r * np.pi / 2) + p[:X] * np.sin(r * np.pi / 2)
        out = np.vstack([out, p[X:]])
    return out
piece = lambda x, a, b: x[int(round(a * SR)) - X:int(round(b * SR))]
if cut["track"] == "strangers":
    inst = load(os.path.join(REF, "sep", "htdemucs", "audio", "no_vocals.wav"))
    n = min(len(mix), len(inst)); mix, inst = mix[:n], inst[:n]; t = np.arange(n) / SR
    clean = mix.copy()
    for a, b in ((19.36, 25.70), (30.36, 33.46)):           # where the other host talks: voice-free music, lifted back to the level of the drops
        w = (np.clip((t - a) / 0.04, 0, 1) * np.clip((b - t) / 0.04, 0, 1))[:, None]; clean = clean * (1 - w) + inst * 2.6 * w
    out = join([piece(clean, 2.44, 19.94), piece(clean, 25.94, len(clean) / SR)])
    fade_in = 0.08                                           # it starts mid-phrase
else:
    P, O = cut["beat"], cut["lead"]                          # beat length and where the first beat falls in the file
    loop = piece(mix, O, O + 16 * P)
    out = join([piece(mix, 4 * P + X / SR, O + 16 * P)] + [loop] * 5)
    fade_in = 0.03
m = int(cut["dur"] * SR); out = np.vstack([out, np.zeros((max(0, m - len(out)), 2), np.float32)])[:m]
tt = np.arange(m) / SR
out *= np.clip(tt / fade_in, 0, 1)[:, None]
out *= np.clip((cut["dur"] - tt) / 0.5, 0, 1)[:, None]
raw = os.path.join(HERE, "out", "raw.wav"); wf.write(raw, SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), "-c:a", "pcm_s16le", os.path.join(HERE, "out", "audio.wav")], check=True)
os.remove(raw)
print("track %s, length %.2f s" % (cut["track"], m / SR))
