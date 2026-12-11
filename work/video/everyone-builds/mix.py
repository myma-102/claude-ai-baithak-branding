"""Cut the backing track for builds.html from the reel audio the client supplied.

  python3 mix.py <video or audio file with the track>   -> out/music.wav

The supplied clip plays to 16.1 s (30 beats of 0.4545 s after a 2.47 s lead-in). The film needs about four
more seconds for its end card, so the last 8 beats are played a second time, then a fade. Nothing else is
changed. The track is the client's choice and is not kept in the repository.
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
first = a[: s(T0 + 30 * BEAT)].copy()
again = a[s(T0 + 22 * BEAT): s(16.38)].copy()
x = 256; ramp = np.linspace(0, 1, x)[:, None]
first[-x:] = first[-x:] * (1 - ramp) + a[s(T0 + 22 * BEAT) - x: s(T0 + 22 * BEAT)] * ramp
mix = np.concatenate([first, again])
f = s(0.5); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
with wave.open(os.path.join(out, "music.wav"), "wb") as o:
    o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes(np.clip(mix, -32768, 32767).astype("<i2").tobytes())
os.remove(raw)
print("music %.3f s" % (len(mix) / SR))
