"""Lays the song under the reel:  python3 audio.py <a|b> <file with the audio>

The audio is used whole and untouched from its first sample (no cuts, no added sounds), so the picture stays on its
bars and the same sound can be chosen in Instagram. It is only brought to a common level (about -14 LUFS, never
clipping) and faded out over the last moments of the reel. Writes out/<a|b>/audio.wav (48 kHz stereo)."""
import os, sys, json, re, subprocess, numpy as np, scipy.io.wavfile as wf
V, SRC = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
cut = json.load(open(os.path.join(HERE, "media", V, "cut.json"))); DUR = cut["dur"]; FADE = 0.35 if V == "a" else 0.5
out = os.path.join(HERE, "out", V); os.makedirs(out, exist_ok=True); g = os.path.join(out, "tmp48.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-vn", "-t", str(DUR), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", g], check=True)
log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", g, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
_, x = wf.read(g); os.remove(g); x = x.astype(np.float32) / 32768
m = int(round(DUR * SR)); y = np.zeros((m, 2), np.float32); n = min(m, len(x)); y[:n] = x[:n]
gain = min(-14.0 - lufs, 20 * np.log10(0.94 / np.abs(y).max()))          # to -14 LUFS if the peaks allow it
y *= 10 ** (gain / 20); tt = np.arange(m) / SR
y *= np.clip(tt / 0.01, 0, 1)[:, None]; y *= np.clip((DUR - tt) / FADE, 0, 1)[:, None]
wf.write(os.path.join(out, "audio.wav"), SR, (y * 32767).astype(np.int16))
print("audio %s: %.2f s, source %.1f LUFS, gain %+.1f dB" % (V, m / SR, lufs, gain))
