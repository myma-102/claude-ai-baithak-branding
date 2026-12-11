"""Cut the backing track for builds.html from the reel audio the client supplied.

  python3 mix.py <video or audio file with the track>   -> out/music.wav

Takes the first 16.45 s of the supplied clip (its music ends there) and fades the last third of a second.
Nothing else is changed. The track is the client's choice and is not kept in the repository.
"""
import os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR, BEAT, T0 = 44100, 0.4545, 2.47
out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
raw = os.path.join(out, "src.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", raw], check=True)
w = wave.open(raw); a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2).astype(np.float32)
s = lambda t: int(round(t * SR))
mix = a[: s(16.45)].copy()
f = s(0.35); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
with wave.open(os.path.join(out, "music.wav"), "wb") as o:
    o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes(np.clip(mix, -32768, 32767).astype("<i2").tobytes())
os.remove(raw)
print("music %.3f s" % (len(mix) / SR))
