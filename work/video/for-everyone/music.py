"""Upbeat backing track and sound effects for one reel, synthesised from scratch (no samples, no existing song).

  python3 music.py <reel 1|2|3>      reads out/t<T>.sfx.json (written by render.js), writes out/t<T>.wav

  1  dance-pop, 140 BPM, C minor: four-on-the-floor kick, bright chord stabs, plucked lead
  2  drum and bass (the light, melodic kind), 172 BPM, A minor: quick breakbeat, piano chords, mallet arpeggio
  3  bouncy hip-hop, 92 BPM, E minor: stomp-stomp-clap, funky bass, brass-style stabs

Clean sounds only, no distortion. Same three grooves as the Session 8 reels, each moved to a different key so the
two sets do not sound identical. Shape: intro on beats 0-4, full band 4-8, a build 8-12, the main part until
endBeat, then a soft landing for the end card.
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
rng = np.random.default_rng(180 + TP)
bus = {k: np.zeros(N) for k in ("kick", "drum", "bass", "chord", "lead", "pad", "fx")}
KEY = {1: 3, 2: -2, 3: 2}[TP]                       # semitones away from the Session 8 versions
hz = lambda n: 440.0 * 2 ** ((n + KEY - 69) / 12)
def add(b, t, sig, g=1.0):
    i = int(round(t * SR))
    if i < 0: sig = sig[-i:]; i = 0
    if i >= N: return
    j = min(N, i + len(sig)); bus[b][i:j] += sig[: j - i] * g
def filt(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR
def saw(f, n, det=0.006):
    t = np.arange(n) / SR; return sum(2 * ((t * f * (1 + d) + ph) % 1) - 1 for d, ph in ((-det, .1), (0, .4), (det, .7))) / 3

# ---------- instruments ----------
def kick(v=1.0, soft=False):
    t = tt(.3); f = 50 + 110 * np.exp(-t * 30)
    return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (8 if soft else 11)) + filt(rng.standard_normal(len(t)), "bandpass", [1500, 5000]) * np.exp(-t * 240) * (.12 if soft else .22)) * 1.5) * v
def snare(v=1.0):
    t = tt(.22); return (filt(rng.standard_normal(len(t)), "bandpass", [900, 7500]) * np.exp(-t * 22) * .8 + np.sin(2 * np.pi * 200 * t) * np.exp(-t * 30) * .5) * v
def clap(v=1.0):
    t = tt(.22); out = np.zeros(len(t))
    for d in (0, .010, .021, .030): out += filt(rng.standard_normal(len(t)), "bandpass", [1000, 4800]) * np.exp(-np.maximum(t - d, 0) * 48) * (t >= d)
    return out / 2.6 * v
def hat(v=1.0, d=.03):
    t = tt(max(.06, d * 5)); return filt(rng.standard_normal(len(t)), "bandpass", [6500, 12500], 3) * np.exp(-t / d) * v
def shaker(v=1.0):
    t = tt(.09); return filt(rng.standard_normal(len(t)), "bandpass", [4500, 10000]) * np.sin(np.pi * np.minimum(1, t / .09)) ** 2 * v
def tom(f, v=1.0):
    t = tt(.32); return np.sin(2 * np.pi * np.cumsum(f * (1 + .4 * np.exp(-t * 22))) / SR) * np.exp(-t * 10) * v
def bass(n, d, v=1.0, pluck=True):
    t = tt(d); f = hz(n); s = np.sin(2 * np.pi * f * t) * .55 + filt(saw(f, len(t), .003), "lowpass", 1100) * .8      # enough upper harmonics to be heard on a phone
    env = np.minimum(1, t * 250) * (np.exp(-t / d * 2.4) if pluck else np.minimum(1, (d - t) * 40))
    return np.tanh(s * 1.4) * env * v
def stab(notes, d, v=1.0, bright=3200):
    """A bright chord hit: three detuned saws per note with a filter that closes as it rings."""
    n = int(d * SR); t = np.arange(n) / SR; s = sum(saw(hz(k), n, .008) for k in notes) / len(notes); out = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        fc = 350 + bright * np.exp(-(i / SR) * 9)
        out[i:i + seg] = sosfilt(butter(2, fc, "lowpass", fs=SR, output="sos"), s[max(0, i - seg):i + seg])[-min(seg, n - i):]
    return out * np.minimum(1, t * 600) * np.exp(-t / d * 3.2) * v
def brass(notes, d, v=1.0):
    n = int(d * SR); t = np.arange(n) / SR; s = sum(saw(hz(k), n, .004) for k in notes) / len(notes)
    s = filt(s, "lowpass", 2400) + filt(s, "bandpass", [700, 1500]) * .5
    return s * np.minimum(1, t * 90) * np.minimum(1, (d - t) * 30) * (.75 + .25 * np.exp(-t * 7)) * v
def piano(notes, d, v=1.0):
    t = tt(d); out = np.zeros(len(t))
    for k in notes:
        f = hz(k); out += (np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 5) + .2 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 9) + .08 * np.sin(2 * np.pi * 5 * f * t) * np.exp(-t * 14))
    return out / len(notes) * np.minimum(1, t * 400) * np.exp(-t / d * 2.6) * v
def pluck(n, d, v=1.0, bright=3800):
    t = tt(d); f = hz(n); s = filt(saw(f, len(t), .004) * .7 + np.sin(2 * np.pi * f * t) * .5, "lowpass", bright)
    return s * np.minimum(1, t * 500) * np.exp(-t / d * 4.2) * v
def mallet(n, d, v=1.0):
    t = tt(d); f = hz(n); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 20)) * np.exp(-t / d * 4.5) * np.minimum(1, t * 600) * v * .8
def pad(notes, d, v=1.0, top=1800):
    n = int(d * SR); t = np.linspace(0, 1, n); s = filt(sum(saw(hz(k), n, .007) for k in notes) / len(notes), "lowpass", top)
    return s * np.minimum(1, t * 8) * np.minimum(1, (1 - t) * 6) * v
def sweep(d, lo, hi, v=1.0, shape=1.5):
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        fc = lo * (hi / lo) ** (i / n)
        out[i:i + seg] = sosfilt(butter(2, [fc * .7, min(fc * 1.5, SR / 2 - 200)], "bandpass", fs=SR, output="sos"), x[max(0, i - seg):i + seg])[-min(seg, n - i):]
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** shape * v
def riser(beats, v=.5): n = int(beats * B * SR); return sweep(beats * B, 400, 7000, v, .01) * np.linspace(0, 1, n) ** 2
def cym(v=1.0, d=.7): t = tt(1.8); return filt(rng.standard_normal(len(t)), "bandpass", [4000, 11000]) * np.exp(-t / d) * np.minimum(1, t * 300) * v
def roll(b0, beats, step=.25, v=.6):
    k = 0
    while k * step < beats: add("drum", (b0 + k * step) * B, snare(v * (.4 + .6 * k * step / beats))); k += 1

# ---------- sound effects from the picture: short and soft, so they support the cuts without getting in the way ----------
def fx_slam(): t = tt(.25); return np.sin(2 * np.pi * np.cumsum(60 + 80 * np.exp(-t * 30)) / SR) * np.exp(-t * 14) * .7
def fx_impact(): t = tt(.9); x = np.sin(2 * np.pi * np.cumsum(42 + 60 * np.exp(-t * 10)) / SR) * np.exp(-t * 4.5) * .8; c = cym(.25, .4)[: len(x)]; x[: len(c)] += c; return x
def fx_scratch(): return sweep(.18, 2500, 700, .35, .6)
def fx_glitch(): t = tt(.1); return np.sin(2 * np.pi * np.cumsum(1400 - 9000 * t) / SR) * np.exp(-t * 30) * .18 + sweep(.1, 2000, 6000, .15)
def fx_whoosh(): return sweep(.3, 500, 6000, .4)
def fx_shutter():
    t = tt(.14); c = filt(rng.standard_normal(len(t)), "bandpass", [1800, 7000]); return (c * np.exp(-t * 90) + c * np.exp(-np.maximum(t - .06, 0) * 110) * (t >= .06) * .8) * .3
def fx_pop(): t = tt(.09); return np.sin(2 * np.pi * np.cumsum(520 + 900 * t / .09) / SR) * np.exp(-t * 45) * .3
def fx_tick(): t = tt(.05); return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120) * .15
def fx_riser2(): return riser(2, .45)
FX = dict(slam=fx_slam, impact=fx_impact, scratch=fx_scratch, glitch=fx_glitch, whoosh=fx_whoosh, shutter=fx_shutter, pop=fx_pop, tick=fx_tick, riser2=fx_riser2)
for e in info["sfx"]:
    if e["k"] in FX: add("fx", e["t"], FX[e["k"]]())

# ---------- the three tracks ----------
if TP == 1:                                   # dance-pop in A minor: Am F C G, one chord per bar
    CH = [[57, 60, 64, 69], [53, 57, 60, 65], [55, 60, 64, 67], [55, 59, 62, 67]]; ROOT = [45, 41, 36, 43]
    RH = [0, .75, 1.5, 2.5, 3.25]              # where the chord stabs fall in a bar
    MEL = [76, 79, 81, 79, 76, 74, 72, 74, 76, 79, 84, 81, 79, 76, 74, 76]
    bar = lambda b: ((b - 0) // 4) % 4
    for b0 in range(0, END, 4):
        full = b0 >= 12 or 4 <= b0 < 8
        for r in RH:
            if b0 == 8 and r > 0: continue
            add("chord", (b0 + r) * B, stab(CH[bar(b0)], B * (3.5 if b0 == 8 else 1.1), .9, 900 if b0 < 4 else 3200 if full else 2000))
        for q in range(4):
            b = b0 + q
            if full:
                add("kick", b * B, kick()); add("bass", (b + .5) * B, bass(ROOT[bar(b0)] - 12, B * .5, .9)); add("drum", (b + .5) * B, hat(.4, .05))
                for h in (.25, .75): add("drum", (b + h) * B, hat(.14, .02))
            if (full and q in (1, 3)) or (b0 < 4 and q in (1, 3)): add("drum", b * B, clap(.75))
            if b0 >= 12 and b0 >= 20:
                for e in (0, .5): add("lead", (b + e) * B, pluck(MEL[int(((b - 20) * 2 + e * 2)) % 16], B * .9, .5))
        if b0 >= 12 and (b0 - 12) % 8 == 0: add("drum", b0 * B, cym(.4))
    add("fx", 2 * B, riser(2)); add("drum", 4 * B, cym(.45)); add("kick", 8 * B, kick()); add("drum", 8 * B, cym(.5))
    add("pad", 8 * B, pad(CH[2], 4 * B, .5)); roll(10, 2); add("fx", 10 * B, riser(2))
    add("pad", END * B, pad([57, 60, 64, 69, 71], (BEATS - END) * B, .6)); add("kick", END * B, kick()); add("drum", END * B, cym(.45, 1.0))
    add("chord", END * B, stab(CH[0], B * 4, .9)); add("bass", END * B, bass(33, B * 3, .8, pluck=False))
    for k, n in enumerate([81, 84, 88]): add("lead", (END + 1 + k) * B, pluck(n, B * 2, .4))
elif TP == 2:                                 # melodic drum and bass in B minor: Bm G D A
    CH = [[59, 62, 66, 71], [55, 59, 62, 67], [57, 62, 66, 69], [57, 61, 64, 69]]; ROOT = [47, 43, 38, 45]
    ARP = lambda c: [c[0] + 12, c[2] + 12, c[1] + 12, c[3] + 12, c[2] + 12, c[1] + 12, c[3] + 12, c[2] + 12]
    for b in range(3):                        # one clean hit for each word of the hook
        add("chord", b * B, piano(CH[0], B * .9, 1.0)); add("kick", b * B, kick(.9)); add("drum", b * B, clap(.5))
    roll(3, 1)
    def groove(b0, drums=True):
        c = CH[((b0 - 12) // 4) % 4 if b0 >= 12 else 0]; r = ROOT[((b0 - 12) // 4) % 4 if b0 >= 12 else 0]
        for at in (0, 1.5, 2.5): add("chord", (b0 + at) * B, piano(c, B * 1.6, .9))
        add("bass", b0 * B, bass(r - 12, B * 2.4, .9, pluck=False)); add("bass", (b0 + 2.5) * B, bass(r - 5, B * 1.4, .75, pluck=False))
        if drums:
            add("kick", b0 * B, kick()); add("kick", (b0 + 2.5) * B, kick(.9)); add("drum", (b0 + 1) * B, snare(.95)); add("drum", (b0 + 3) * B, snare(.95))
            for h in range(8): add("drum", (b0 + h * .5) * B, hat(.34 if h % 2 == 0 else .2, .025))
            add("drum", (b0 + 1.75) * B, hat(.12, .02)); add("drum", (b0 + 3.75) * B, snare(.2))
        return c
    groove(4); add("drum", 4 * B, cym(.45))
    add("pad", 8 * B, pad(CH[1], 4 * B, .55)); add("chord", 8 * B, piano(CH[1], B * 3, 1.0)); add("kick", 8 * B, kick()); add("drum", 8 * B, cym(.5))
    add("chord", 10 * B, piano(CH[3], B * 2, .9)); roll(10, 2, .25, .55); add("fx", 10 * B, riser(2))
    for b0 in range(12, END, 4):
        c = groove(b0); a = ARP(c)
        if b0 >= 20:
            for k in range(8): add("lead", (b0 + k * .5) * B, mallet(a[k], B * .9, .55))
        if (b0 - 12) % 8 == 0: add("drum", b0 * B, cym(.4)); add("pad", b0 * B, pad(c, 8 * B, .3))
    add("pad", END * B, pad([59, 62, 66, 71, 73], (BEATS - END) * B, .6)); add("kick", END * B, kick()); add("drum", END * B, cym(.45, 1.0))
    add("chord", END * B, piano(CH[0], B * 6, 1.0)); add("bass", END * B, bass(35, B * 4, .8, pluck=False))
    for k, n in enumerate([83, 86, 90]): add("lead", (END + 1.5 + k * 1.5) * B, mallet(n, B * 3, .5))
else:                                         # bouncy hip-hop in D minor: Dm Bb F C
    CH = [[62, 65, 69], [58, 62, 65], [60, 65, 69], [60, 64, 67]]; ROOT = [38, 34, 41, 36]
    RIFF = [74, 77, 74, 72, 69, 72, 74, 77]
    for b0 in range(0, END, 4):
        k = (b0 // 4) % 4; full = b0 >= 12
        add("kick", b0 * B, kick(1.0, soft=True)); add("kick", (b0 + 1) * B, kick(1.0, soft=True)); add("drum", (b0 + 2) * B, clap(.9)); add("drum", (b0 + 2) * B, snare(.45))
        if b0 >= 4 and b0 != 8:              # brass-style hits land with the words of the hook, then carry the groove
            add("chord", b0 * B, brass(CH[k], B * .45, .8)); add("chord", (b0 + 1) * B, brass(CH[k], B * .45, .8)); add("chord", (b0 + 2) * B, brass([n + 12 for n in CH[k]], B * (.9 if full else 1.4), .7))
            if full: add("chord", (b0 + 3.5) * B, brass(CH[(k + 1) % 4], B * .4, .6))
        if full:
            add("kick", (b0 + 1.75) * B, kick(.7, soft=True)); add("kick", (b0 + 3.5) * B, kick(.8, soft=True))
            for h in range(8): add("drum", (b0 + h * .5 + (.08 if h % 2 else 0)) * B, shaker(.35 if h % 2 == 0 else .22))
            for at, n, ln in ((0, ROOT[k], .8), (1, ROOT[k], .45), (1.5, ROOT[k] + 12, .4), (2.5, ROOT[k] + 7, .45), (3.5, ROOT[k], .45)): add("bass", (b0 + at) * B, bass(n - 12 if n > 40 else n, B * ln, .9))
            for e in range(4): add("lead", (b0 + e) * B + (0 if e % 2 == 0 else 0), mallet(RIFF[((b0 - 12) + e) % 8], B * 1.2, .5))
        else: add("bass", b0 * B, bass(ROOT[0] - 12 if b0 < 4 else ROOT[k], B * 3.5, .7, pluck=False))
    add("fx", 2 * B, riser(2, .35)); add("chord", 8 * B, brass(CH[0] + [74], B * 3.4, .9)); add("drum", 8 * B, cym(.45))
    for q in range(6): add("drum", (10.5 + q * .25) * B, tom(170 - q * 14, .6))
    add("drum", 12 * B, cym(.4))
    add("pad", END * B, pad([62, 65, 69, 72, 76], (BEATS - END) * B, .6)); add("kick", END * B, kick(1.0, soft=True)); add("drum", END * B, cym(.4, 1.0))
    add("chord", END * B, brass(CH[0] + [74], B * 3, .8)); add("bass", END * B, bass(26, B * 3.5, .8, pluck=False))
    for q, n in enumerate([74, 77, 81]): add("lead", (END + 1 + q) * B, mallet(n, B * 2.5, .5))

# ---------- mixdown ----------
kenv = lfilter([1 - np.exp(-1 / (.07 * SR))], [1, -np.exp(-1 / (.07 * SR))], np.abs(bus["kick"])); duck = 1 - np.clip(kenv * 2.2, 0, .4)
def room(x, sec, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = filt(r.standard_normal(n) * np.exp(-np.arange(n) / (sec * SR / 5)), "bandpass", [300, 6000]); ir /= np.sqrt(np.sum(ir ** 2))
    m = 1 << (len(x) + n - 2).bit_length(); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
def norm(x, lvl):
    p = np.percentile(np.abs(x), 99.9); return x * (lvl / p) if p > 0 else x
ch, ld, pd = norm(bus["chord"], .62), norm(bus["lead"], .44), norm(bus["pad"], .3)
BASS = {1: .26, 2: .17, 3: .28}[TP]; KICK = {1: .5, 2: .46, 3: .5}[TP]
dl = int(.75 * B * SR); echo = np.zeros(N); echo[dl:] = ld[:-dl] * .35
dry = norm(bus["kick"], KICK) + norm(bus["drum"], .44 if TP == 1 else .55) + (filt(norm(bus["bass"], BASS), "highpass", 45) + ch + pd) * duck + ld + filt(bus["fx"], "highpass", 70) * .3
send = norm(bus["drum"], .5) * .25 + ch * .4 + ld * .5 + pd * .5
st = np.stack([dry + echo * .6 + room(send, 1.2, 1) * .22, dry + echo + room(send, 1.2, 2) * .22], 1)
st = filt(filt(st.T, "highpass", 35), "lowpass", 14500).T                        # no rumble, no fizz
st = np.tanh(st / np.percentile(np.abs(st), 99.8) * .95) / np.tanh(.95)
st = st[: int(DUR * SR)]; f = int(.7 * SR); st[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; st *= .9 / np.max(np.abs(st))
with wave.open(os.path.join(HERE, "out", "t%d.wav" % TP), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
sec = lambda a, b: 20 * np.log10(np.sqrt(np.mean(st[int(a * B * SR):int(b * B * SR)] ** 2)) + 1e-9)
print("t%d.wav %.2fs %d bpm, %d effects | rms hook %.1f  edit %.1f  end %.1f dB" % (TP, DUR, BPM, len(info["sfx"]), sec(0, 12), sec(12, END), sec(END, BEATS)))
