"""Builds the soundtrack:  python3 audio.py <reference dir>

<reference dir> holds audio.wav, the track taken from the reference reel. Its music runs to 16.9 s; what follows in
the reference is the Instagram end-card sound, which is left out. Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
REF = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
cut = json.load(open(os.path.join(HERE, "media", "cut.json")))
tmp = os.path.join(HERE, "out", "ref48.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(REF, "audio.wav"), "-t", "16.95", "-ar", str(SR), "-ac", "2", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-c:a", "pcm_s16le", tmp], check=True)
sr, x = wf.read(tmp); os.remove(tmp)
x = x.astype(np.float32) / 32768
n = int(cut["dur"] * SR)
out = np.zeros((n, 2), np.float32); out[:len(x)] = x[:n]
t = np.arange(n) / SR
out *= np.clip((16.93 - t) / 0.05, 0, 1)[:, None]          # the track stops here; a 50 ms ramp avoids a click
out *= np.clip(t / 0.01, 0, 1)[:, None]
wf.write(os.path.join(HERE, "out", "audio.wav"), SR, (out * 32767).astype(np.int16))
print("audio %.2fs, peak %.2f" % (n / SR, np.abs(out).max()))
