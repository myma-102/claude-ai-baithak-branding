"""An original 30 second backing track for nexttime.html, synthesised from scratch (no samples, no existing song).

  python3 music.py        -> out/music.wav   (needs numpy and scipy)

136 BPM, D minor, 68 beats. Sections follow the cut list in nexttime.html:
  0-8 two invitations swiped away, 8-24 Session 5, 24-40 Session 7 (lead joins), 40-44 "this time",
  44-50 one hit per photo, 50-52 three hits, 52-68 Session 8 drop and ending.
"""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter

SR = 44100
BPM = 136
B = 60 / BPM
BEATS = 68
N = int(round(BEATS * B * SR)) + SR          # one extra second for the tail
rng = np.random.default_rng(13)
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

def womp(v=1.0):
    """A falling 'aww' for each swiped invitation."""
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = hz(57) * 2 ** (-t * 1.6)
    s = filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR), "lowpass", 900)
    return s * np.minimum(1, t * 60) * np.exp(-t * 4) * v * 0.6

ROOTS = [38, 34, 41, 36]                      # D, Bb, F, C
ARPS = {38: [74, 69, 77, 69, 74, 81, 77, 74], 34: [74, 70, 77, 70, 74, 82, 77, 74],
        41: [72, 69, 77, 69, 72, 81, 77, 72], 36: [72, 67, 76, 67, 72, 79, 76, 72]}
CHUG16 = [1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0]
KICK16 = [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0]      # broken beat: 1, the 'a' of 2, 3, the 'and' of 3

def groove(b0, b1, lead=False, lift=1.0):
    for b in range(b0, b1):
        bar, beat = (b - b0) // 4, (b - b0) % 4
        root = ROOTS[bar % 4]; t = b * B
        for q in range(4):
            if KICK16[beat * 4 + q]: add("kick", t + q * B / 4, kick(1.0 if q == 0 else 0.85))
        if beat in (1, 3): add("snare", t, snare(0.95))
        add("hat", t + B / 2, hat(0.5, 0.06))
        for q in range(4):
            add("hat", t + q * B / 4, hat(0.16 if q % 2 else 0.26))
        for q in range(2):
            add("bass", t + q * B / 2, bass_note(root if q == 0 else root + 12, B / 2 * 0.95, 0.9))
        for q in range(4):
            if CHUG16[beat * 4 + q]:
                add("gtr", t + q * B / 4, chug(root + 12, B / 4 * (1.9 if (beat * 4 + q) in (5, 14) else 1.0), 0.5 * lift, open_=(beat * 4 + q) in (0, 8)))
        if lead:
            arp = ARPS[root]
            for q in range(2):
                add("lead", t + q * B / 2, pluck(arp[(beat * 2 + q) % 8], B / 2, 0.42))

# 0-8: a quiet pad; each invitation arrives with a bell and leaves with a swipe and a falling tone
add("pad", 0, pad([50, 57, 62], 8 * B, 0.3))
for b in (0, 2.5): add("lead", b * B, bell(86, 0.9)); add("lead", b * B + 0.09, bell(81, 0.6))
for b in (2, 4.5): add("fx", b * B - 0.05, whoosh(0.3, 600, 6000, 0.5)); add("lead", b * B + 0.16, womp(0.9))
for b in (5.5, 6.5): add("kick", b * B, kick()); add("fx", b * B, boom(0.6))
for k, b in enumerate([6.5, 7, 7.25, 7.5, 7.625, 7.75, 7.875]): add("snare", b * B, snare(0.4 + 0.08 * k))
add("fx", 4 * B, riser(4, 0.5))

# 8-24 Session 5, 24-40 Session 7
groove(8, 24)
groove(24, 40, lead=True)
for b in (8, 24):
    add("fx", b * B, crash(0.5)); add("fx", b * B, boom(0.8))
add("snare", 23.5 * B, snare(0.7)); add("snare", 23.75 * B, snare(0.8))
for b in (39, 39.25, 39.5, 39.75): add("snare", b * B, snare(0.75))
for b in (10, 14, 16, 18, 26, 28, 30, 34): add("fx", b * B - 0.2, whoosh(0.36, 500, 7500, 0.42))
for b in (21, 37): add("fx", b * B, crash(0.32, 0.5))
for k in range(8): add("fx", (30 + k * 0.4) * B + 0.3, hat(0.5, 0.02))          # photos landing on the pile

# 40-44: drums out. "next time" is struck, "this time" lands, the button is pressed
add("fx", 40 * B, boom(0.9)); add("fx", 40 * B, crash(0.4))
add("pad", 40 * B, pad([50, 57, 62, 65], 4 * B, 0.55))
add("fx", 41 * B - 0.05, whoosh(0.25, 800, 7000, 0.5))
add("kick", 42 * B, kick()); add("fx", 42 * B, boom(0.7)); add("snare", 42 * B, snare(0.7))
add("lead", 43 * B, bell(81, 0.9)); add("lead", 43 * B + 0.1, bell(86, 0.9)); add("lead", 43 * B + 0.2, bell(93, 0.8))
add("fx", 42 * B, riser(2, 0.4))

# 44-50: one hit per photo, climbing
for k, b in enumerate(range(44, 50)):
    add("kick", b * B, kick()); add("snare", b * B, snare(0.8)); add("fx", b * B, boom(0.4))
    add("gtr", b * B, chug([50, 50, 53, 53, 55, 57][k], B * 0.9, 0.7, open_=True))
    add("bass", b * B, bass_note([38, 38, 41, 41, 43, 45][k], B * 0.9, 0.9))
    add("hat", b * B + B / 2, hat(0.5, 0.06))
for b in (49.5, 49.75): add("snare", b * B, snare(0.8))

# 50-52: three hits for the three lines
for b in (50, 50.67, 51.33):
    add("kick", b * B, kick()); add("fx", b * B, boom(0.7)); add("gtr", b * B, chug(50, B * 0.6, 0.7, open_=True))
add("fx", 50 * B, riser(2, 0.6))
for k, b in enumerate([51.5, 51.625, 51.75, 51.875]): add("snare", b * B, snare(0.55 + 0.1 * k))

# 52-66 drop for Session 8, then one last chord that rings out
groove(52, 66, lead=True, lift=1.15)
add("fx", 52 * B, crash(0.6)); add("fx", 52 * B, boom(1.0))
add("fx", 60 * B, crash(0.35))
add("kick", 66 * B, kick()); add("fx", 66 * B, crash(0.55, 1.4)); add("fx", 66 * B, boom(0.9))
add("gtr", 66 * B, chug(50, 2.6, 0.75, open_=True)); add("bass", 66 * B, bass_note(26, 2.2, 0.9))
add("lead", 66 * B, pluck(86, 1.4, 0.4))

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
for name, (a, b) in {"hook": (0, 8), "s5": (8, 24), "s7": (24, 40), "turn": (40, 44), "hits": (44, 52), "drop": (52, 66), "end": (66, 68)}.items():
    seg = st[int(a * B * SR):int(b * B * SR)]
    print("%-6s rms %.1f dB  peak %.1f dB" % (name, rms(seg), 20 * np.log10(np.max(np.abs(seg)) + 1e-9)))
