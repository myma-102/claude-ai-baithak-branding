"""Sound for one talking reel:  python3 audio.py <id>   (after prep.py and render.js, which writes out/<id>.sfx.json)
The speakers' own voices carry the reel: the segments are joined, cleaned a little (rumble filter, light noise reduction,
gentle compression) and levelled. Under them sits a very quiet synthesised bed that opens up only on the end card,
plus soft effects on the cuts. Writes out/<id>.wav (48 kHz stereo)."""
import json, os, sys, wave, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, lfilter
rid = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media", rid); OUT = os.path.join(HERE, "out")
reel = json.load(open(os.path.join(M, "reel.json"))); info = json.load(open(os.path.join(OUT, rid + ".sfx.json")))
SR = 48000; DUR = info["duration"]; BODY = info["body"]; N = int(DUR * SR)
def read(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
    return a.reshape(-1, w.getnchannels())
# ---------- voice: join the segments exactly as long as their pictures ----------
voice = np.zeros((N, 2)); f = int(.008 * SR)
for i, s in enumerate(reel["segs"]):
    a = read(os.path.join(M, "s%d.wav" % i)); n = int(round(s["dur"] * SR)); a = a[:n]
    a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]
    i0 = int(round(s["t0"] * SR)); voice[i0:i0 + len(a)] += a
tmp = os.path.join(OUT, rid + ".voice.wav")
with wave.open(tmp, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(voice, -1, 1) * 32767).astype("<i2").tobytes())
room = any(s["src"].startswith("ph") for s in reel["segs"])                      # phone clips are room sound and need more help
chain = "highpass=f=85," + ("afftdn=nr=12:nf=-38," if room else "afftdn=nr=6:nf=-45,") + "acompressor=threshold=-22dB:ratio=3:attack=8:release=160:makeup=3,loudnorm=I=-15:TP=-1.5:LRA=9"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", chain, "-ar", str(SR), "-ac", "2", os.path.join(OUT, rid + ".voice2.wav")], check=True)
voice = read(os.path.join(OUT, rid + ".voice2.wav")); voice = np.vstack([voice, np.zeros((max(0, N - len(voice)), 2))])[:N]; voice[int(BODY * SR):] = 0
# ---------- a quiet bed ----------
rng = np.random.default_rng(7); BPM = 96; B = 60 / BPM; hz = lambda n: 440.0 * 2 ** ((n - 69) / 12)
def filt(x, kind, fq, order=2): return sosfilt(butter(order, fq, kind, fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR
bed = np.zeros(N); fx = np.zeros(N)
def add(buf, t, sig, g=1.0):
    i = int(round(t * SR))
    if i < 0: sig = sig[-i:]; i = 0
    if i >= N: return
    j = min(N, i + len(sig)); buf[i:j] += sig[: j - i] * g
def keys(notes, d, v=1.0):
    t = tt(d); out = sum(np.sin(2 * np.pi * hz(n) * t) + .3 * np.sin(4 * np.pi * hz(n) * t) * np.exp(-t * 5) for n in notes) / len(notes)
    return out * np.minimum(1, t * 200) * np.exp(-t / d * 2.2) * v
def kick(v=1.0): t = tt(.25); return np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 12) * v
def shaker(v=1.0): t = tt(.08); return filt(rng.standard_normal(len(t)), "bandpass", [5000, 10000]) * np.sin(np.pi * t / .08) ** 2 * v
def clap(v=1.0): t = tt(.18); return filt(rng.standard_normal(len(t)), "bandpass", [1000, 4500]) * np.exp(-t * 40) * v
CH = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]
for k in range(int(DUR / B) + 1):
    t = k * B; c = CH[(k // 4) % 4]
    if k % 4 == 0: add(bed, t, keys(c, 4 * B, .9)); add(bed, t, keys([c[0] - 24], 3 * B, .7))
    if k % 4 == 2: add(bed, t + B / 2, keys(c[1:], 1.5 * B, .5))
    if k % 2 == 0: add(bed, t, kick(.9))
    if k % 4 == 2: add(bed, t, clap(.35))
    for e in (0, .5): add(bed, t + e * B, shaker(.3 if e == 0 else .2))
# ---------- soft effects on the cuts ----------
def sweep(d, lo, hi, v=1.0):
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        fc = lo * (hi / lo) ** (i / n); out[i:i + seg] = sosfilt(butter(2, [fc * .7, min(fc * 1.5, SR / 2 - 200)], "bandpass", fs=SR, output="sos"), x[max(0, i - seg):i + seg])[-min(seg, n - i):]
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5 * v
FX = dict(whoosh=lambda: sweep(.28, 500, 6000, .35), tick=lambda: np.sin(2 * np.pi * 1500 * tt(.04)) * np.exp(-tt(.04) * 120) * .12,
          pop=lambda: np.sin(2 * np.pi * np.cumsum(520 + 900 * tt(.09) / .09) / SR) * np.exp(-tt(.09) * 45) * .3,
          slam=lambda: np.sin(2 * np.pi * np.cumsum(60 + 80 * np.exp(-tt(.25) * 30)) / SR) * np.exp(-tt(.25) * 14) * .5,
          impact=lambda: np.sin(2 * np.pi * np.cumsum(42 + 60 * np.exp(-tt(.8) * 10)) / SR) * np.exp(-tt(.8) * 5) * .6)
for e in info["sfx"]: add(fx, e["t"], FX[e["k"]]())
# ---------- mix: the bed stays far under the voices and comes up for the end card ----------
level = np.ones(N) * .05; i0 = int(BODY * SR); r = int(.5 * SR); level[i0:] = .32; level[max(0, i0 - r):i0] = np.linspace(.05, .32, min(r, i0)); level[:int(.4 * SR)] = np.linspace(.2, .05, int(.4 * SR))
bed = bed / (np.percentile(np.abs(bed), 99.9) + 1e-9) * level
mix = voice + (bed + fx * .5)[:, None]
mix = np.tanh(mix * 1.05) / np.tanh(1.05); fo = int(.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]; mix *= .93 / np.max(np.abs(mix))
with wave.open(os.path.join(OUT, rid + ".wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
for p in (tmp, os.path.join(OUT, rid + ".voice2.wav")): os.remove(p)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print("%s.wav %.1fs | voice %.1f dB  bed under voice %.1f dB  end card %.1f dB" % (rid, DUR, db(voice[: i0]), db(bed[: i0]), db(mix[i0:])))
