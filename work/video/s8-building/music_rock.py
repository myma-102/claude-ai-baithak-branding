"""Rock backing track and sound effects for one reel, synthesised from scratch (no samples, no existing song).

  python3 music_rock.py <reel 1|2|3>  (first version, replaced by music.py)   reads out/t<T>.sfx.json (written by render.js), writes out/t<T>.wav

  1  hard rock, 140 BPM, E: palm-muted riff, double-tracked distorted guitars, lead in the second half
  2  punk, 172 BPM, A: stabs on the hook words, then fast downstroked power chords
  3  stomp rock, 92 BPM, drop D: stomp-stomp-clap, then the full band comes in heavy

Guitars and bass are plucked-string models pushed through an overdrive and a speaker filter; drums are
synthesised. Every reel shares one shape: hook on beats 0-12, the edit until endBeat, a ring-out for the end card.
"""
import json, os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter

TP = int(sys.argv[1])
HERE = os.path.dirname(os.path.abspath(__file__))
info = json.load(open(os.path.join(HERE, "out", "t%d.sfx.json" % TP)))
SR, BPM = 44100, info["bpm"]; B = 60 / BPM
DUR, BEATS, END = info["duration"], int(info["beats"]), int(info["endBeat"])
N = int(DUR * SR) + SR
rng = np.random.default_rng(80 + TP)
hz = lambda n: 440.0 * 2 ** ((n - 69) / 12)
def filt(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR
bus = {k: np.zeros(N) for k in ("gl", "gr", "lead", "bass", "kick", "snare", "cym", "perc", "fx")}
def add(b, t, sig, g=1.0):
    i = int(round(t * SR))
    if i < 0: sig = sig[-i:]; i = 0
    if i >= N: return
    j = min(N, i + len(sig)); bus[b][i:j] += sig[: j - i] * g

# ---------- plucked string ----------
_cache = {}
def string(f, dur, decay=.996, seed=0, soft=.35):
    key = (round(f, 2), round(dur, 3), decay, seed, soft)
    if key in _cache: return _cache[key]
    P = max(2, int(round(SR / f - .5))); n = int(dur * SR); periods = int(n * 1.06) // P + 3
    r = np.random.default_rng(seed); buf = lfilter([1 - soft], [1, -soft], r.uniform(-1, 1, P)); buf -= buf.mean()
    out = np.empty(periods * P)
    for p in range(periods):
        out[p * P:(p + 1) * P] = buf; buf = decay * .5 * (buf + np.roll(buf, 1))
    real = SR / (P + .5)                                                   # a whole-sample period is slightly off pitch: resample to the exact note
    out = np.interp(np.arange(n) * (f / real), np.arange(len(out)), out, right=0.0)
    f_ = int(.004 * SR); out[-f_:] *= np.linspace(1, 0, f_)
    _cache[key] = out; return out
def chord(root, dur, palm, take, kind="power"):
    det = 1 + (.0025 if take else -.0025)
    notes = [root, root + 7] + ([] if palm else [root + 12])
    if kind == "single": notes = [root]
    s = sum(string(hz(n) * det, dur, .975 if palm else .9965, seed=take * 100 + n, soft=.6 if palm else .3) for n in notes)
    if palm: s = s * np.exp(-tt(dur)[: len(s)] * 16)
    return s
def amp(x, gain=14.0, bright=4600):
    x = filt(x, "highpass", 95); x = np.tanh(x * gain); x = x - .15 * x * x          # a little asymmetry, like a valve stage
    x = np.tanh(filt(x, "lowpass", 6000) * 2.2)
    return filt(filt(x, "lowpass", bright, 4), "highpass", 100) + .25 * filt(x, "bandpass", [1700, 3200])
def guitar(events, radio=None):
    """events: (beat, root midi, beats long, palm). Two takes, hard left and right."""
    for take, b in ((0, "gl"), (1, "gr")):
        dry = np.zeros(N)
        for (bt, root, ln, palm) in events:
            s = chord(root, ln * B * (.55 if palm else .98), palm, take); i = int((bt * B + (.004 if take else 0)) * SR)
            if i < N: j = min(N, i + len(s)); dry[i:j] += s[: j - i]
        wet = amp(dry)
        if radio: wet = filt(wet, "bandpass", radio)
        bus[b] += wet
def lead(notes):
    dry = np.zeros(N)
    for (bt, n, ln) in notes:
        s = string(hz(n), ln * B, .9985, seed=900 + n, soft=.2); t = tt(ln * B)[: len(s)]
        s = s * (1 + .0 * t); i = int(bt * B * SR)
        if i < N: j = min(N, i + len(s)); dry[i:j] += s[: j - i]
    bus["lead"] += amp(dry, 22.0, 5200)
def bass(events):
    dry = np.zeros(N)
    for (bt, root, ln) in events:
        s = string(hz(root - 12), ln * B * .95, .997, seed=500 + root, soft=.7); i = int(bt * B * SR)
        if i < N: j = min(N, i + len(s)); dry[i:j] += s[: j - i]
    bus["bass"] += filt(np.tanh(filt(dry, "lowpass", 900) * 4), "lowpass", 1400)

# ---------- drums ----------
def kick(v=1.0):
    t = tt(.3); f = 48 + 150 * np.exp(-t * 34)
    return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) + filt(rng.standard_normal(len(t)), "bandpass", [1800, 6000]) * np.exp(-t * 260) * .5) * 2.2) * v
def snare(v=1.0):
    t = tt(.3); n = filt(rng.standard_normal(len(t)), "bandpass", [600, 9500]) * np.exp(-t * 15)
    return np.tanh((n * 1.0 + (np.sin(2 * np.pi * 196 * t) + .6 * np.sin(2 * np.pi * 330 * t)) * np.exp(-t * 24) * .8) * 1.8) * v
def hat(v=1.0, d=.035):
    t = tt(max(.06, d * 5)); return filt(rng.standard_normal(len(t)), "highpass", 7000, 4) * np.exp(-t / d) * v
def crash(v=1.0, d=.9):
    t = tt(2.6); s = filt(rng.standard_normal(len(t)), "highpass", 3800) + .3 * sum(np.sin(2 * np.pi * f * t + f) for f in (3140, 4270, 5330, 6710))
    return s * np.exp(-t / d) * np.minimum(1, t * 400) * v * .6
def tom(f, v=1.0):
    t = tt(.4); fr = f * (1 + .5 * np.exp(-t * 20)); return np.tanh(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 8) * 1.6) * v
def stomp(v=1.0):
    t = tt(.5); f = 42 + 60 * np.exp(-t * 20)
    return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + filt(rng.standard_normal(len(t)), "lowpass", 500) * np.exp(-t * 30) * 1.2) * 2.4) * v
def clap(v=1.0):
    t = tt(.3); out = np.zeros(len(t))
    for k in range(7):
        d = k * .009 + rng.uniform(0, .006); out += filt(rng.standard_normal(len(t)), "bandpass", [900, 5200]) * np.exp(-np.maximum(t - d, 0) * 38) * (t >= d)
    return out / 3.2 * v
def fill(b0, n=8, step=.25, to="snare"):
    for k in range(n): add(to, (b0 + k * step) * B, snare(.45 + .5 * k / n))
def rock_beat(b0, b1, hats="closed", busy=False):
    for b in range(b0, b1):
        q = (b - b0) % 4
        if q in (0, 2): add("kick", b * B, kick())
        if q == 1 and busy: add("kick", (b + .5) * B, kick(.85))
        if q == 2 and busy: add("kick", (b + .5) * B, kick(.7))
        if q in (1, 3): add("snare", b * B, snare())
        for h in (0, .5): add("cym", (b + h) * B, hat(.5 if h == 0 else .32, .03) if hats == "closed" else hat(.5, .09))
        if (b - b0) % 8 == 0: add("cym", b * B, crash(.9))

# ---------- sound effects from the picture ----------
def sweep(d, lo, hi, v=1.0, shape=1.5):
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        fc = lo * (hi / lo) ** (i / n)
        out[i:i + seg] = sosfilt(butter(2, [fc * .7, min(fc * 1.5, SR / 2 - 200)], "bandpass", fs=SR, output="sos"), x[max(0, i - seg):i + seg])[-min(seg, n - i):]
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** shape * v
def boom(v=1.0):
    t = tt(1.2); f = 36 + 70 * np.exp(-t * 9); return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.6) * 2.2) * v
def fx_slam(): t = tt(.35); return (boom(.7)[: len(t)] * np.exp(-t * 9) + filt(rng.standard_normal(len(t)), "bandpass", [300, 3000]) * np.exp(-t * 45) * .5)
def fx_impact(): x = boom(.95); c = crash(.5, .6)[: len(x)]; x[: len(c)] += c; return x
def fx_scratch(): return sweep(.2, 3000, 600, .7, .6)
def fx_glitch():
    t = tt(.16); x = np.sign(np.sin(2 * np.pi * np.cumsum(300 + 2500 * (np.floor(t * 60) % 3)) / SR)) * .25 + rng.standard_normal(len(t)) * .3
    return np.round(x * 4) / 4 * (np.floor(t * 45) % 2) * np.exp(-t * 9)
def fx_whoosh(): return sweep(.32, 500, 7500, .5)
def fx_shutter():
    t = tt(.16); c = filt(rng.standard_normal(len(t)), "bandpass", [1800, 9000]); return (c * np.exp(-t * 90) + c * np.exp(-np.maximum(t - .06, 0) * 110) * (t >= .06) * .8) * .5
def fx_pop(): t = tt(.09); return np.sin(2 * np.pi * np.cumsum(520 + 900 * t / .09) / SR) * np.exp(-t * 45) * .35
def fx_tick(): t = tt(.05); return np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120) * .2
def fx_riser2(): n = int(2 * B * SR); t = np.linspace(0, 1, n); return sweep(2 * B, 300, 9000, .7, .01) * t ** 2
FX = dict(slam=fx_slam, impact=fx_impact, scratch=fx_scratch, glitch=fx_glitch, whoosh=fx_whoosh, shutter=fx_shutter, pop=fx_pop, tick=fx_tick, riser2=fx_riser2)
for e in info["sfx"]:
    if e["k"] in FX: add("fx", e["t"], FX[e["k"]]())

# ---------- the three songs ----------
def eighths(b0, bars, cycle):
    ev = []
    for k in range(bars * 8):
        root, palm = cycle[(k // 8) % len(cycle)][k % 8]
        if root is not None: ev.append((b0 + k * .5, root, .5, palm))
    return ev
if TP == 1:                                   # hard rock in E
    A = [(40, 1), (40, 1), (43, 0), (40, 1), (40, 1), (45, 0), (43, 0), (40, 1)]
    Bb = [(40, 1), (40, 1), (43, 0), (40, 1), (40, 1), (47, 0), (45, 0), (43, 0)]
    D = [(48, 0), (48, 1), (47, 0), (47, 1), (45, 0), (45, 1), (43, 0), (47, 0)]
    guitar(eighths(0, 1, [A]), radio=[500, 2200])                       # the riff alone, thin, under the first line of the hook
    for b in range(4): add("cym", b * B, hat(.45, .03))
    add("fx", 2 * B, fx_riser2(), .8)
    guitar(eighths(4, 1, [A]) + eighths(8, 1, [D]) + eighths(12, (END - 12) // 4, [A, Bb, A, D]) + [(END, 40, 5, 0)])
    bass([(4 + k * .5, A[k][0], .5) for k in range(8)] + [(8 + k * .5, D[k][0], .5) for k in range(8)] +
         [(b0 + k * .5, [A, Bb, A, D][((b0 - 12) // 4) % 4][k][0], .5) for b0 in range(12, END, 4) for k in range(8)] + [(END, 40, 5)])
    rock_beat(4, 11, busy=True); fill(11, 4); rock_beat(12, END, busy=True)
    add("cym", END * B, crash(1.0, 1.3)); add("kick", END * B, kick())
    lead([(b, n, 1) for b, n in zip(range(28, END), [76, 79, 76, 74, 71, 74, 76, 76, 79, 81, 79, 76])])
elif TP == 2:                                 # punk in A
    P = lambda r: [(r, 0)] * 8
    for b in range(3):                        # one stab for each word of the hook
        guitar([(b, 45, .45, 0)]); add("kick", b * B, kick()); add("snare", b * B, snare(.7)); add("cym", b * B, hat(.6, .07))
    bass([(b, 45, .45) for b in range(3)]); fill(3, 4)
    guitar(eighths(4, 1, [P(45)]) + [(8, 42, 2, 0), (10, 40, 2, 0)] + eighths(12, (END - 12) // 4, [P(45), P(50), P(42), P(40)]) + [(END, 45, 6, 0)])
    bass([(4 + k * .5, 45, .5) for k in range(8)] + [(8, 42, 2), (10, 40, 2)] +
         [(b0 + k * .5, [45, 50, 42, 40][((b0 - 12) // 4) % 4], .5) for b0 in range(12, END, 4) for k in range(8)] + [(END, 45, 6)])
    rock_beat(4, 8, hats="open", busy=True); add("cym", 8 * B, crash(1.0)); add("kick", 8 * B, kick()); add("kick", 10 * B, kick()); add("cym", 10 * B, crash(.7)); fill(10, 8)
    rock_beat(12, END, hats="open", busy=True)
    for b0 in range(19, END, 8): fill(b0 + .0, 4)
    add("cym", END * B, crash(1.0, 1.3)); add("kick", END * B, kick())
    mel = [73, 76, 73, 71, 69, 71, 73, 76, 78, 76, 73, 76, 81, 80, 76, 73]
    lead([(28 + k, mel[k % 16], 1) for k in range(max(0, END - 28))])
else:                                         # stomp rock in drop D
    for b0 in range(0, END, 4):               # stomp, stomp, clap
        for q in (0, 1): add("perc", (b0 + q) * B, stomp())
        add("perc", (b0 + 2) * B, clap()); add("perc", (b0 + 2) * B + .012, clap(.7))
        if b0 >= 12: add("cym", (b0 + 3) * B, hat(.4, .08))
    r1 = [(0, 38, .5, 0), (1, 38, .5, 0), (2, 41, 1.6, 0)]; r2 = [(0, 38, .5, 0), (1, 38, .5, 0), (2, 43, 1.6, 0)]
    h1 = [(0, 38, .9, 0), (1, 38, .5, 0), (1.5, 38, .5, 1), (2, 41, 1, 0), (3, 43, .5, 0), (3.5, 41, .5, 0)]
    h2 = [(0, 38, .9, 0), (1, 38, .5, 0), (1.5, 38, .5, 1), (2, 46, 1, 0), (3, 45, .5, 0), (3.5, 43, .5, 0)]
    ev = [(4 + b, r, l, p) for (b, r, l, p) in r1] + [(8, 38, 3.8, 0)]
    for k, b0 in enumerate(range(12, END, 4)): ev += [(b0 + b, r, l, p) for (b, r, l, p) in (h1 if k % 2 == 0 else h2)]
    guitar(ev + [(END, 38, 6, 0)])
    bass([(b, r, l) for (b, r, l, p) in ev if b >= 8] + [(END, 38, 6)])
    add("cym", 8 * B, crash(1.0)); [add("perc", (10.5 + k * .25) * B, tom(150 - k * 14, .8)) for k in range(6)]
    for b0 in range(12, END, 4):
        add("kick", b0 * B, kick()); add("kick", (b0 + 1) * B, kick()); add("kick", (b0 + 1.5) * B, kick(.7)); add("snare", (b0 + 2) * B, snare(1.0))
        if (b0 - 12) % 8 == 0: add("cym", b0 * B, crash(.9))
    add("cym", END * B, crash(1.0, 1.4)); add("kick", END * B, kick())
    lead([(16, 62, 2), (18, 65, 2), (20, 67, 1), (21, 65, 1), (22, 62, 2)][: max(0, (END - 16) // 2 + 1)])

# ---------- mixdown ----------
def room(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = filt(r.standard_normal(n) * np.exp(-np.arange(n) / (sec * SR / 5)), "bandpass", [250, 7000]); ir /= np.sqrt(np.sum(ir ** 2))
    m = 1 << (len(x) + n - 2).bit_length(); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
def norm(x, lvl):
    p = np.percentile(np.abs(x), 99.9); return x * (lvl / p) if p > 0 else x
gl, gr = norm(bus["gl"], .5), norm(bus["gr"], .5); ld = norm(bus["lead"], .3)
dl = int(.75 * B * SR); echo = np.zeros(N); echo[dl:] = ld[:-dl] * .35
centre = norm(bus["kick"], .95) + norm(bus["snare"], .7) + norm(bus["bass"], .55) + norm(bus["perc"], .9) + bus["fx"] * .55 + ld
send = norm(bus["snare"], .7) * .5 + norm(bus["perc"], .9) * .45 + norm(bus["cym"], .4) * .3 + ld * .4 + (gl + gr) * .08
cym = norm(bus["cym"], .38)
L = centre + gl * .95 + gr * .2 + cym * .9 + echo * .6 + room(send, 1.1, 1) * .3
R = centre + gr * .95 + gl * .2 + cym * 1.0 + echo + room(send, 1.1, 2) * .3
st = np.stack([L, R], 1)
st = np.tanh(st / np.percentile(np.abs(st), 99.5) * 1.15) / np.tanh(1.15)
st = st[: int(DUR * SR)]; f = int(.6 * SR); st[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; st *= .94 / np.max(np.abs(st))
with wave.open(os.path.join(HERE, "out", "t%d.wav" % TP), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
sec = lambda a, b: 20 * np.log10(np.sqrt(np.mean(st[int(a * B * SR):int(b * B * SR)] ** 2)) + 1e-9)
print("t%d.wav %.2fs %d bpm, %d effects | rms hook %.1f  edit %.1f  end %.1f dB" % (TP, DUR, BPM, len(info["sfx"]), sec(0, 12), sec(12, END), sec(END, BEATS)))
