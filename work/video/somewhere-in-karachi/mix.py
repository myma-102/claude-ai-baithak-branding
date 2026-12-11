"""Cut the backing track for karachi.html from the reel audio the client supplied.

  python3 mix.py <video or audio file with the track>   -> out/music.wav

The supplied clip has a quiet chant ("to the left, to the right") until the beat lands at 4.35 s, then 16 beats
(0.4935 s each) and a short tail. The film needs about four more seconds for its end card, so the last 8 beats
are played a second time, then the tail, then a fade. Nothing else is changed. The track is the client's choice
and is not kept in the repository.
"""
import os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR, BEAT, DROP = 44100, 0.4935, 4.35
out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
raw = os.path.join(out, "src.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", raw], check=True)
w = wave.open(raw); a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2).astype(np.float32)
s = lambda t: int(round(t * SR))
first = a[: s(DROP + 16 * BEAT)]                       # intro and all 16 beats
again = a[s(DROP + 8 * BEAT): s(12.85)].copy()         # the last 8 beats and the tail
x = 256                                                # 6 ms crossfade at the join
ramp = np.linspace(0, 1, x)[:, None]
first[-x:] = first[-x:] * (1 - ramp) + a[s(DROP + 8 * BEAT) - x: s(DROP + 8 * BEAT)] * ramp
mix = np.concatenate([first, again])
f = s(0.45); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
with wave.open(os.path.join(out, "music.wav"), "wb") as o:
    o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes(np.clip(mix, -32768, 32767).astype("<i2").tobytes())
os.remove(raw)
print("music %.3f s" % (len(mix) / SR))
