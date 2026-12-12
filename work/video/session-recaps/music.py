"""Backing track and sound effects for one recap reel, synthesised from scratch (no samples, no existing song).

  python3 music.py <session> <format 1|2|3>     reads out/s<N>-t<T>.sfx.json (written by render.js), writes out/s<N>-t<T>.wav

Each format has its own groove (1: driving, 128 BPM; 2: slow and wide, 100 BPM; 3: bouncy, 120 BPM) and each
session plays it in a different key, so the eighteen reels do not all sound the same. The sound effects (whoosh,
shutter, pop, card, tick, thud, impact, riser) land exactly where the picture asks for them.
"""
import json, os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter

SN, TP = int(sys.argv[1]), int(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
info = json.load(open(os.path.join(HERE, "out", "s%d-t%d.sfx.json" % (SN, TP))))
SR, BPM = 44100, info["bpm"]; B = 60 / BPM
DUR = info["duration"]; BEATS = int(round(DUR / B)); N = int(DUR * SR) + SR
KEY = {2: 0, 3: 2, 4: -2, 5: 3, 6: -3, 7: 5}.get(SN, 0)
rng = np.random.default_rng(SN * 10 + TP)
bus = {k: np.zeros(N) for k in ("kick", "drum", "bass", "mus", "pad", "fx")}
hz = lambda n: 440.0 * 2 ** ((n + KEY - 69) / 12)

def add(b, t, sig, g=1.0):
    i = int(round(t * SR))
    if i < 0: sig = sig[-i:]; i = 0
    if i >= N: return
    j = min(N, i + len(sig)); bus[b][i:j] += sig[: j - i] * g
def filt(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR
def saw(f, n, det=0.005):
    t = np.arange(n) / SR; return sum(2 * ((t * f * (1 + d)) % 1) - 1 for d in (-det, 0, det)) / 3
def kick(v=1.0):
    t = tt(.32); f = 46 + 130 * np.exp(-t * 28)
    return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + filt(rng.standard_normal(len(t)), "highpass", 2500) * np.exp(-t * 220) * .3) * 1.8) * v
def snare(v=1.0):
    t = tt(.26); return np.tanh((filt(rng.standard_normal(len(t)), "bandpass", [1400, 8500]) * np.exp(-t * 18) * .9 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 26) * .6) * 1.5) * v
def clap(v=1.0):
    t = tt(.22); e = sum(np.exp(-np.maximum(t - d, 0) * 60) * (t >= d) for d in (0, .011, .023)) / 2
    return filt(rng.standard_normal(len(t)), "bandpass", [900, 6000]) * e * v
def hat(v=1.0, d=.03):
    t = tt(.14); return filt(rng.standard_normal(len(t)), "highpass", 7500, 4) * np.exp(-t / d) * v
def bass(n, d, v=1.0):
    t = tt(d); f = hz(n); s = filt(saw(f, len(t)) * .7 + np.sin(2 * np.pi * f * t) * .8, "lowpass", 600)
    return np.tanh(s * 2) * np.minimum(1, t * 300) * np.exp(-t / d * 2.2) * v
def pluck(n, d, v=1.0, bright=4200):
    t = tt(d); f = hz(n); s = filt(saw(f, len(t)) * .6 + np.sign(np.sin(2 * np.pi * f * t)) * .2, "lowpass", bright)
    return s * np.minimum(1, t * 400) * np.exp(-t / d * 4.5) * v
def mallet(n, d, v=1.0):
    t = tt(d); f = hz(n); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)) * np.exp(-t / d * 5) * np.minimum(1, t * 500) * v * .7
def keys(n, d, v=1.0):
    t = tt(d); f = hz(n); return (np.sin(2 * np.pi * f * t) * .8 + np.sin(2 * np.pi * 2 * f * t) * .25 * np.exp(-t * 6) + np.sin(2 * np.pi * 3 * f * t) * .1 * np.exp(-t * 9)) * np.exp(-t / d * 2.4) * np.minimum(1, t * 250) * v * .6
def pad(notes, d, v=1.0, top=2400):
    n = int(d * SR); t = np.linspace(0, 1, n); s = sum(saw(hz(k), n, .007) for k in notes) / len(notes); out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        out[i:i + seg] = sosfilt(butter(2, 300 + top * (i / n) ** 1.3, "lowpass", fs=SR, output="sos"), s[max(0, i - seg):i + seg])[-min(seg, n - i):]
    return out * np.minimum(1, t * 10) * np.minimum(1, (1 - t) * 8) * v
def sweep(d, lo, hi, v=1.0, shape=1.5):
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        fc = lo * (hi / lo) ** (i / n)
        out[i:i + seg] = sosfilt(butter(2, [fc * .7, min(fc * 1.5, SR / 2 - 200)], "bandpass", fs=SR, output="sos"), x[max(0, i - seg):i + seg])[-min(seg, n - i):]
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** shape * v
def boom(v=1.0):
    t = tt(1.3); f = 38 + 70 * np.exp(-t * 9); return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.4) * 2.2) * v
def crash(v=1.0, d=1.0):
    t = tt(2.2); return filt(rng.standard_normal(len(t)), "highpass", 4500) * np.exp(-t / d) * v

# ---------- sound effects ----------
def fx_whoosh(): return sweep(.34, 500, 7500, .5)
def fx_swish(): return sweep(.22, 1200, 9000, .4)
def fx_thud(): return boom(.55)[: int(.5 * SR)] * np.exp(-tt(.5) * 4)
def fx_impact(): x = boom(.9); x[: int(2.2 * SR)][: len(x)] += crash(.35, .7)[: len(x)]; return x
def fx_shutter():
    t = tt(.16); c = filt(rng.standard_normal(len(t)), "bandpass", [1800, 9000])
    return (c * np.exp(-t * 90) + c * np.exp(-np.maximum(t - .06, 0) * 110) * (t >= .06) * .8) * .55
def fx_pop():
    t = tt(.09); return np.sin(2 * np.pi * np.cumsum(520 + 900 * t / .09) / SR) * np.exp(-t * 45) * .4
def fx_card():
    t = tt(.12); return (filt(rng.standard_normal(len(t)), "bandpass", [700, 5000]) * np.exp(-t * 55) * .5 + np.sin(2 * np.pi * 140 * t) * np.exp(-t * 40) * .5)
def fx_tick():
    t = tt(.05); return np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120) * .25
def fx_riser2():
    n = int(2 * B * SR); t = np.linspace(0, 1, n); return (sweep(2 * B, 300, 9000, .7, .01) + np.sin(2 * np.pi * np.cumsum(hz(57) * 2 ** (t * 2)) / SR) * .22) * t ** 2
FX = dict(whoosh=fx_whoosh, swish=fx_swish, thud=fx_thud, impact=fx_impact, shutter=fx_shutter, pop=fx_pop, card=fx_card, tick=fx_tick, riser2=fx_riser2)
for e in info["sfx"]:
    if e["k"] in FX: add("fx", e["t"], FX[e["k"]]())

# ---------- music ----------
END = BEATS - (6 if TP == 2 else 8 if TP == 1 else 6)          # where the end card starts
if TP == 1:      # driving: four on the floor, off-beat bass, saw arpeggio
    ROOT = [45, 41, 48, 43]; ARP = {45: [69, 72, 76, 72], 41: [69, 72, 77, 72], 48: [67, 72, 76, 72], 43: [67, 71, 74, 71]}
    add("pad", 0, pad([45, 52, 57], 4 * B, .35))
    for b in range(4, END):
        r = ROOT[((b - 4) // 4) % 4]; t = b * B
        add("kick", t, kick()); add("drum", t + B / 2, hat(.5, .06))
        if b % 2: add("drum", t, snare(.8))
        for q in range(4): add("drum", t + q * B / 4, hat(.15 if q % 2 else .22))
        add("bass", t + B / 2, bass(r, B / 2, .95)); add("bass", t + B * .75, bass(r + 12, B / 4, .5))
        if b >= 8:
            for q in range(2): add("mus", t + q * B / 2, pluck(ARP[r][(b * 2 + q) % 4], B / 2, .42))
    for b in (0, 1.5, 3): add("kick", b * B, kick(.9))
    add("pad", END * B, pad([45, 52, 57, 60], (BEATS - END) * B, .5)); add("kick", END * B, kick())
    for b in range(END, BEATS - 2, 2): add("mus", b * B, pluck(81 - (b - END), B * 1.5, .35))
elif TP == 2:    # slow and wide: half-time drums, warm keys, long pads
    CH = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 60]]; MEL = [74, 77, 81, 77, 74, 72, 69, 72]
    for k in range(0, BEATS, 4):
        c = CH[(k // 4) % 4]; add("pad", k * B, pad(c, min(4, BEATS - k) * B, .5, 1800))
        if k < END: add("bass", k * B, bass(c[0] - 12, 3 * B, .9)); add("bass", (k + 2.5) * B, bass(c[0] - 12, B, .6))
    for b in range(3, END):
        t = b * B
        if (b - 3) % 4 == 0: add("kick", t, kick(.95))
        if (b - 3) % 4 == 2: add("drum", t, snare(.7)); add("drum", t, clap(.5))
        add("drum", t + B / 2, hat(.3, .05)); add("drum", t, hat(.16))
        add("mus", t, keys(MEL[(b - 3) % 8], B * 1.6, .55))
        if b % 2: add("mus", t + B / 2, keys(MEL[(b - 2) % 8] + 12, B, .25))
    for b in range(END, BEATS - 1, 2): add("mus", b * B, keys(74 + 3 * ((b - END) // 2), B * 2.5, .5))
else:            # bouncy: syncopated kick, claps, mallets in a major key
    ROOT = [48, 45, 41, 43]; ARP = {48: [72, 76, 79, 84, 79, 76], 45: [69, 72, 76, 81, 76, 72], 41: [65, 69, 72, 77, 72, 69], 43: [67, 71, 74, 79, 74, 71]}
    for b in range(0, END):
        r = ROOT[(b // 4) % 4]; t = b * B; q = b % 4
        if q in (0, 2): add("kick", t, kick())
        if q == 2: add("kick", t + B * .75, kick(.7))
        if q in (1, 3): add("drum", t, clap(.8))
        add("drum", t + B / 2, hat(.45, .05)); add("drum", t + B / 4, hat(.14)); add("drum", t + 3 * B / 4, hat(.14))
        add("bass", t, bass(r - 12 if q == 0 else r, B * .45, .9)); add("bass", t + B / 2, bass(r, B * .4, .7))
        if b >= 4:
            for k in range(2): add("mus", t + k * B / 2, mallet(ARP[r][(b * 2 + k) % 6], B * .9, .6))
        if b % 4 == 0: add("pad", t, pad([r + 12, r + 16, r + 19], 4 * B, .3, 2000))
    add("pad", END * B, pad([60, 64, 67, 72], (BEATS - END) * B, .5)); add("kick", END * B, kick())
    for b in range(END, BEATS - 2): add("mus", b * B, mallet([72, 76, 79, 84][(b - END) % 4], B * 1.2, .5))
add("fx", (BEATS - 1.5) * B, boom(.5))

# ---------- mixdown ----------
kenv = lfilter([1 - np.exp(-1 / (.06 * SR))], [1, -np.exp(-1 / (.06 * SR))], np.abs(bus["kick"])); duck = 1 - np.clip(kenv * 1.5, 0, .55)
dry = bus["kick"] * .9 + bus["drum"] * .5 + (bus["bass"] * .6 + bus["mus"] * .55 + bus["pad"] * .45) * duck + bus["fx"] * .6
def room(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = filt(r.standard_normal(n) * np.exp(-np.arange(n) / (sec * SR / 5)), "bandpass", [300, 6000]); ir /= np.sqrt(np.sum(ir ** 2))
    m = 1 << (len(x) + n - 2).bit_length(); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
send = bus["drum"] * .2 + bus["mus"] * .5 + bus["pad"] * .4 + bus["fx"] * .3
dl = int(.75 * B * SR); echo = np.zeros(N); echo[dl:] = bus["mus"][:-dl] * .28
st = np.stack([dry + echo * .8 + room(send, 1.3, 1) * .22, dry + echo + room(send, 1.3, 2) * .22], 1)
st = np.tanh(st / np.percentile(np.abs(st), 99.7) * .8 * 1.25) / np.tanh(1.25)
st = st[: int(DUR * SR)]; f = int(.5 * SR); st[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; st *= .93 / np.max(np.abs(st))
with wave.open(os.path.join(HERE, "out", "s%d-t%d.wav" % (SN, TP)), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("s%d-t%d.wav %.2fs  %d bpm  %d effects  rms %.1f dB" % (SN, TP, DUR, BPM, len(info["sfx"]), 20 * np.log10(np.sqrt(np.mean(st ** 2)))))
