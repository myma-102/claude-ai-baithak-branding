"""Builds the soundtrack:  python3 audio.py <music file> <voiceover file> <session lines file> <opening and closing lines file>

<voiceover file> is one take of the whole script (ElevenLabs, voice "Aakif"); the second file is a later take, same
voice and direction, of the three lines that name Sessions two, three and four; the third is the take of the
reworded opening lines and the line over the list of venues. cut.py lists, for each sentence,
which recording it is in, its first and last sound there, and when it is heard in the reel. Each sentence is lifted out whole: the cut is made in
the silence either side of it (checked below), never at a word, and it is placed so its first sound lands on time.

<music file> is a 42 s instrumental made for this reel with ElevenLabs Music: funk-pop at exactly 120 BPM, a light
16 s opening, then the full groove, a two-bar pattern, to 40 s. It is used from 10.02 s, which puts its beats on the
half seconds and the full groove on the door opening at 6.0 s, and is extended by repeating whole bars of the groove:
10.02-36.02, then 20.02-36.02, then 28.02 to its end, which lands on the end card's stamp. The music sits well under
the voice and comes up where nobody is speaking; the final chord is given a short tail.
A soft whoosh is added on each change of venue. Writes out/audio.wav (48 kHz stereo)."""
import os, sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt, fftconvolve
MUSIC, VOICES = sys.argv[1], sys.argv[2:5]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
PHASE = 0.018                         # the track's beats fall 18 ms after the half seconds
PIECES = [(10 + PHASE, 36 + PHASE), (20 + PHASE, 36 + PHASE), (28 + PHASE, 40 + PHASE)]
cut = json.load(open(os.path.join(HERE, "media", "cut.json"))); DUR = cut["dur"]; FPS = cut["fps"]
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
def load(f, af=None):
    g = os.path.join(HERE, "out", "tmp48.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-ar", str(SR), "-ac", "2", *(["-af", af] if af else []), "-c:a", "pcm_s16le", g], check=True)
    _, x = wf.read(g); os.remove(g); return x.astype(np.float32) / 32768
m = int(round(DUR * SR)); tt = np.arange(m) / SR; rng = np.random.default_rng(4)

# ---- music
x = load(MUSIC, "loudnorm=I=-14:TP=-1.5:LRA=11")
X = int(0.012 * SR); r = np.linspace(0, 1, X)[:, None]       # 12 ms equal-power crossfade at each join
piece = lambda a, b: x[int(round(a * SR)) - X:int(round(b * SR))]
music = piece(*PIECES[0])[X:].copy()
for a, b in PIECES[1:]:
    p = piece(a, b); music[-X:] = music[-X:] * np.cos(r * np.pi / 2) + p[:X] * np.sin(r * np.pi / 2); music = np.vstack([music, p[X:]])
stop = len(music) / SR
ir = rng.standard_normal(int(1.6 * SR)).astype(np.float32) * np.exp(-np.arange(int(1.6 * SR)) / (0.32 * SR)); ir /= np.sqrt((ir ** 2).sum())
last = music[-int(0.5 * SR):] * np.linspace(0, 1, int(0.5 * SR))[:, None]
tail = np.stack([fftconvolve(last[:, c], ir) for c in (0, 1)], axis=1).astype(np.float32) * 0.5
bed = np.zeros((m, 2), np.float32); bed[:min(m, len(music))] = music[:m]
t0 = len(music) - len(last); e = min(m, t0 + len(tail)); bed[t0:e] += tail[:e - t0]

# ---- voice
VO = cut["vo"]
takes = [load(f, "highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=11") for f in VOICES]
spoken = lambda n: np.sqrt(np.mean(np.concatenate([takes[n][int(s["a0"] * SR):int(s["a1"] * SR)] for s in VO if s["src"] == n]) ** 2))
for n in range(1, len(takes)): takes[n] *= spoken(0) / spoken(n)            # the later take is brought to the level of the first
voice = np.zeros((m, 2), np.float32); talking = np.zeros(m, np.float32)
for s in VO:
    v = takes[s["src"]]
    level = lambda a, b: 20 * np.log10(np.sqrt((v[max(0, int(a * SR)):int(b * SR)] ** 2).mean()) + 1e-9)
    lead = min(0.06, s["before"] / 2); trail = min(0.16, s["after"] - min(0.06, s["after"] / 2))   # stay inside the silence, clear of the neighbours
    a, b = int((s["a0"] - lead) * SR), int((s["a1"] + trail) * SR); seg = v[a:b].copy()
    fi, fo = int(min(lead, 0.03) * SR), int(min(trail, 0.08) * SR)
    seg[:fi] *= np.linspace(0, 1, fi)[:, None]; seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    head, tail = level(s["a0"] - lead, s["a0"] - lead + 0.02), level(s["a1"] + trail - 0.02, s["a1"] + trail)
    assert head < -40 and tail < -40, "the cut for %s is not in silence (%.0f dB, %.0f dB)" % (s["key"], head, tail)
    i = int((s["t"] - lead) * SR); e = min(m, i + len(seg)); voice[i:e] += seg[:e - i]
    talking[max(0, int((s["t"] - 0.12) * SR)):min(m, int((s["t"] + s["a1"] - s["a0"] + 0.15) * SR))] = 1
    print("  %-5s take %d, cut %.3f-%.3f, in silence (%.0f dB before, %.0f dB after); heard %.2f-%.2f" % (s["key"], s["src"], s["a0"] - lead, s["a1"] + trail, head, tail, s["t"], s["t"] + s["a1"] - s["a0"]))
# the music ducks under the voice: smoothed so it never jumps (about 0.15 s down, 0.35 s back up)
k = int(0.3 * SR); smooth = np.convolve(talking, np.hanning(k) / np.hanning(k).sum(), mode="same")
gain = 10 ** ((-3.0 - 9.5 * smooth) / 20)                      # -3 dB in the gaps, -12.5 dB under speech
bed *= gain[:, None]

out = bed + voice
def whoosh(peak_t, rise=0.24, g=0.03):
    i0, i1 = max(0, int((peak_t - rise) * SR)), int((peak_t + 0.14) * SR); q = np.arange(i1 - i0) / SR
    noise = sosfilt(butter(2, [800, 6000], btype="band", fs=SR, output="sos"), rng.standard_normal(i1 - i0)).astype(np.float32)
    env = np.where(q < rise, (q / rise) ** 2.4, np.exp(-(q - rise) / 0.04))
    out[i0:i1] += (noise * env * g)[:, None]
for V in cut["venues"]: whoosh(V["f0"] / FPS + 0.03)
whoosh(cut["wall"][0] / FPS + 0.05)
out *= np.clip(tt / 0.05, 0, 1)[:, None]; out *= np.clip((DUR - tt) / 0.4, 0, 1)[:, None]
peak = np.abs(out).max(); out *= 0.93 / peak                 # bring the whole mix up to full level (about -14.5 LUFS)
wf.write(os.path.join(HERE, "out", "audio.wav"), SR, (out * 32767).astype(np.int16))
print("audio %.2f s, music stops at %.2f s, stamp at %.2f s, peak %.2f" % (m / SR, stop, cut["hit"] / FPS, 0.93))
