"""An original 30 second backing track for notalecture.html, synthesised from scratch (no samples, no existing song).

  python3 music.py        -> out/music.wav   (needs numpy and scipy)

128 BPM, E minor, 64 beats. Sections follow the cut list in notalecture.html:
  0-4 the question, 4-8 "nope", 8-16 chapter 01, 16-26 chapter 02 (lead joins), 26-40 chapter 03,
  40-48 the count, 48-64 Session 8 drop and ending.
"""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter

SR = 44100
BPM = 128
B = 60 / BPM
BEATS = 64
N = int(round(BEATS * B * SR)) + SR          # one extra second for the tail
rng = np.random.default_rng(21)
mix = {k: np.zeros(N) for k in ("kick", "snare", "hat", "bass", "gtr", "lead", "pad", "fx")}

def hz(n):                       # midi note -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)

def add(bus, start, sig, gain=1.0):
    i = int(round(start * SR))
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]; i = 0
    j = min(N, i + len(sig))
    mix[bus][i:j] += sig[: j - i] * gain

def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)

def env(n, a=0.002, d=0.2, curve=4.0):
    t = np.arange(n) / SR
    e = np.exp(-t / d * curve / 4)
    k = max(1, int(a * SR)); e[:k] *= np.linspace(0, 1, k)
    return e

def saw(f, n, det=0.0):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for d in ((-det, 0, det) if det else (0,)):
        ph = (t * f * (1 + d)) % 1.0
        out += 2 * ph - 1
    return out / (3 if det else 1)

def kick(v=1.0):
    n = int(0.32 * SR); t = np.arange(n) / SR
    f = 46 + 130 * np.exp(-t * 28)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    click = filt(rng.standard_normal(n), "highpass", 2500) * np.exp(-t * 220) * 0.35
    return np.tanh((s + click) * 1.8) * v

def snare(v=1.0):
    n = int(0.28 * SR); t = np.arange(n) / SR
    nz = filt(rng.standard_normal(n), "bandpass", [1400, 8500]) * np.exp(-t * 17)
    body = np.sin(2 * np.pi * (185 * t + 30 * np.exp(-t * 40) / 40)) * np.exp(-t * 26)
    return np.tanh((nz * 0.9 + body * 0.7) * 1.6) * v

def hat(v=1.0, d=0.03):
    n = int(0.16 * SR); t = np.arange(n) / SR
    return filt(rng.standard_normal(n), "highpass", 7500, 4) * np.exp(-t / d) * v

def crash(v=1.0, d=1.1):
    n = int(2.6 * SR); t = np.arange(n) / SR
    return filt(rng.standard_normal(n), "highpass", 4500, 2) * np.exp(-t / d) * v

def boom(v=1.0):
    n = int(1.4 * SR); t = np.arange(n) / SR
    f = 38 + 70 * np.exp(-t * 9)
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2) * 2.2) * v

def whoosh(length=0.34, lo=500, hi=7000, v=1.0):
    n = int(length * SR); x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):                     # band sweeps upward
        p = i / n; fc = lo * (hi / lo) ** p
        sos = butter(2, [fc * 0.7, min(fc * 1.5, SR / 2 - 200)], "bandpass", fs=SR, output="sos")
        out[i:i + seg] = sosfilt(sos, x[max(0, i - seg):i + seg])[-min(seg, n - i):]
    t = np.linspace(0, 1, n)
    return out * np.sin(np.pi * t) ** 1.5 * v

def riser(beats, v=1.0):
    n = int(beats * B * SR); t = np.linspace(0, 1, n)
    x = rng.standard_normal(n); out = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        p = i / n; fc = 300 * (9000 / 300) ** p
        sos = butter(2, [fc * 0.75, min(fc * 1.4, SR / 2 - 200)], "bandpass", fs=SR, output="sos")
        out[i:i + seg] = sosfilt(sos, x[max(0, i - seg):i + seg])[-min(seg, n - i):]
    tone = np.sin(2 * np.pi * np.cumsum(hz(57) * 2 ** (t * 2)) / SR) * 0.25
    return (out + tone) * t ** 2 * v

def bass_note(note, dur, v=1.0):
    n = int(dur * SR); f = hz(note)
    s = saw(f, n, 0.004) * 0.7 + np.sin(2 * np.pi * f * np.arange(n) / SR) * 0.8
    s = filt(s, "lowpass", 620, 2)
    return np.tanh(s * 2.2) * env(n, 0.004, dur * 0.9, 3) * v

def chug(root, dur, v=1.0, open_=False):
    """A distorted power chord (root, fifth, octave)."""
    n = int(dur * SR)
    s = sum(saw(hz(root + k), n, 0.006) for k in (0, 7, 12)) / 3
    s = np.tanh(filt(s, "highpass", 90) * 9)
    s = filt(s, "lowpass", 3600 if open_ else 2300, 2)
    return s * env(n, 0.003, dur * (1.4 if open_ else 0.5), 4) * v

def pluck(note, dur, v=1.0):
    n = int(dur * SR); f = hz(note); t = np.arange(n) / SR
    s = saw(f, n, 0.005) * 0.6 + np.sign(np.sin(2 * np.pi * f * t)) * 0.25
    s = filt(s, "lowpass", 5200, 2)
    return s * env(n, 0.003, dur * 0.55, 5) * v

def pad(notes, dur, v=1.0):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    s = sum(saw(hz(k), n, 0.007) for k in notes) / len(notes)
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):                     # filter opens through the note
        fc = 350 + 2600 * (i / n) ** 1.5
        out[i:i + seg] = sosfilt(butter(2, fc, "lowpass", fs=SR, output="sos"), s[max(0, i - seg):i + seg])[-min(seg, n - i):]
    return out * np.minimum(1, t * 12) * np.minimum(1, (1 - t) * 10) * v

# ---------- arrangement ----------
def bell(note, v=1.0, d=0.5):
    n = int(1.2 * SR); t = np.arange(n) / SR; f = hz(note)
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9) + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)
    return s * np.exp(-t / d * 3) * v * 0.5

ROOTS = [40, 36, 43, 38]                      # E, C, G, D
ARPS = {40: [76, 71, 79, 76, 83, 79, 76, 71], 36: [76, 72, 79, 76, 84, 79, 76, 72],
        43: [74, 71, 79, 74, 83, 79, 74, 71], 38: [74, 69, 78, 74, 81, 78, 74, 69]}
CHUG16 = [1, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0]

def groove(b0, b1, lead=False, lift=1.0, full=True):
    for b in range(b0, b1):
        bar, beat = (b - b0) // 4, (b - b0) % 4
        root = ROOTS[bar % 4]; t = b * B
        add("kick", t, kick())
        if beat in (1, 3): add("snare", t, snare(0.9))
        add("hat", t + B / 2, hat(0.55, 0.07))
        for q in range(4):
            add("hat", t + q * B / 4, hat(0.14 if q % 2 else 0.22))
        add("bass", t + B / 2, bass_note(root, B / 2 * 0.95, 1.0))                 # off-beat bass
        add("bass", t + B * 0.75, bass_note(root + 12, B / 4 * 0.9, 0.6))
        if full:
            for q in range(4):
                if CHUG16[beat * 4 + q]:
                    add("gtr", t + q * B / 4, chug(root + 12, B / 4 * (2.0 if (beat * 4 + q) in (0, 10) else 1.0), 0.5 * lift, open_=(beat * 4 + q) in (0, 10)))
        if lead:
            arp = ARPS[root]
            for q in range(2):
                add("lead", t + q * B / 2, pluck(arp[(beat * 2 + q) % 8], B / 2, 0.42))

# 0-4: three words, three hits, and a held breath
add("pad", 0, pad([52, 59, 64], 4 * B, 0.3))
for b in (0, 1, 2): add("kick", b * B, kick()); add("fx", b * B, boom(0.45))
add("fx", 2 * B, riser(2, 0.45))
for k, b in enumerate([3, 3.25, 3.5, 3.75]): add("snare", b * B, snare(0.5 + 0.1 * k))
# 4-8: "nope" - drums and bass only, then a roll into the first chapter
add("fx", 4 * B, boom(1.0)); add("fx", 4 * B, crash(0.5))
groove(4, 8, full=False)
for k, b in enumerate([7, 7.25, 7.5, 7.625, 7.75, 7.875]): add("snare", b * B, snare(0.45 + 0.08 * k))
add("fx", 6 * B, riser(2, 0.45))

# 8-40: three chapters
groove(8, 16)
groove(16, 40, lead=True)
for b in (8, 16, 26): add("fx", b * B, crash(0.5)); add("fx", b * B, boom(0.8))
for b in (15.5, 15.75, 25.5, 25.75): add("snare", b * B, snare(0.8))
for b in (38.5, 39, 39.25, 39.5, 39.75): add("snare", b * B, snare(0.75))
for b in (10, 12, 14, 18, 22, 24, 28, 30, 33): add("fx", b * B - 0.2, whoosh(0.36, 500, 7500, 0.42))
for b in (36, 38): add("fx", b * B, crash(0.32, 0.5)); add("fx", b * B + 0.18, boom(0.4))
for k in range(6): add("fx", (30 + k * 0.4) * B + 0.3, hat(0.5, 0.02))           # photos landing on the pile

# 40-48: the count. One, two, three, then two slams and a riser
add("fx", 40 * B, boom(0.9)); add("fx", 40 * B, crash(0.4))
add("pad", 40 * B, pad([52, 59, 64, 67], 4 * B, 0.5)); add("pad", 44 * B, pad([48, 55, 60, 64], 4 * B, 0.55))
for b, n in ((40, 76), (41.5, 79), (43, 83)):
    add("lead", b * B, bell(n, 1.0)); add("kick", b * B, kick(0.85))
for b in (44.5, 46): add("kick", b * B, kick()); add("fx", b * B, boom(0.7)); add("snare", b * B, snare(0.65))
for k, b in enumerate([47, 47.25, 47.5, 47.625, 47.75, 47.875]): add("snare", b * B, snare(0.45 + 0.08 * k))
add("fx", 44 * B, riser(4, 0.6))

# 48-62 drop for Session 8, then one last chord that rings out
groove(48, 62, lead=True, lift=1.15)
add("fx", 48 * B, crash(0.6)); add("fx", 48 * B, boom(1.0))
add("fx", 56 * B, crash(0.35))
add("kick", 62 * B, kick()); add("fx", 62 * B, crash(0.55, 1.4)); add("fx", 62 * B, boom(0.9))
add("gtr", 62 * B, chug(52, 2.6, 0.75, open_=True)); add("bass", 62 * B, bass_note(28, 2.2, 0.9))
add("lead", 62 * B, pluck(88, 1.4, 0.4))

# ---------- mixdown ----------
# sidechain: bass, chords, pad and lead duck under each kick
duck = np.ones(N); kenv = np.abs(mix["kick"])
kenv = lfilter([1 - np.exp(-1 / (0.06 * SR))], [1, -np.exp(-1 / (0.06 * SR))], kenv)
duck = 1 - np.clip(kenv * 1.6, 0, 0.6)
dry = (mix["kick"] * 0.95 + mix["snare"] * 0.6 + mix["hat"] * 0.5 +
       (mix["bass"] * 0.62 + mix["gtr"] * 0.5 + mix["pad"] * 0.5 + mix["lead"] * 0.55) * duck + mix["fx"] * 0.5)

def reverb(x, seconds=1.3, seed=1):
    r = np.random.default_rng(seed); n = int(seconds * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (seconds * SR / 5))
    ir = filt(ir, "bandpass", [300, 6000]); ir /= np.sqrt(np.sum(ir ** 2))
    return np.convolve(x, ir)[: len(x)] if len(x) < 4 * SR * 60 else x

def fftconv(x, ir):
    n = len(x) + len(ir) - 1; m = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]

def room(x, seconds, seed):
    r = np.random.default_rng(seed); n = int(seconds * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (seconds * SR / 5))
    ir = filt(ir, "bandpass", [300, 6000]); ir /= np.sqrt(np.sum(ir ** 2))
    return fftconv(x, ir)

send = mix["snare"] * 0.35 + mix["lead"] * 0.5 + mix["pad"] * 0.4 + mix["gtr"] * 0.18 + mix["fx"] * 0.35
dl = int(0.75 * B * SR)                           # dotted-eighth echo on the lead
echo = np.zeros(N); echo[dl:] = mix["lead"][:-dl] * 0.3; echo[2 * dl:] += mix["lead"][:-2 * dl] * 0.14
L = dry + echo * 0.8 + room(send, 1.3, 1) * 0.22
R = dry + echo * 1.0 + room(send, 1.3, 2) * 0.22
st = np.stack([L, R], 1)
st = st / np.percentile(np.abs(st), 99.7) * 0.8
st = np.tanh(st * 1.25) / np.tanh(1.25)           # soft limiter
total = int(round(BEATS * B * SR))
st = st[:total]
fade = int(0.35 * SR); st[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
st *= 0.93 / np.max(np.abs(st))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "music.wav")
os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
rms = lambda a: 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9)
print("wrote", out, "%.2fs" % (total / SR))
for name, (a, b) in {"hook": (0, 8), "ch1": (8, 16), "ch2": (16, 26), "ch3": (26, 40), "count": (40, 48), "drop": (48, 62), "end": (62, 64)}.items():
    seg = st[int(a * B * SR):int(b * B * SR)]
    print("%-6s rms %.1f dB  peak %.1f dB" % (name, rms(seg), 20 * np.log10(np.max(np.abs(seg)) + 1e-9)))
