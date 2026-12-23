"""Second cut of the Session 9 skit reel ("punch" edit):  python3 cut.py <original skit .mp4> <session poster image>

Same footage and words as session9-join, cut differently: a stamped hook, a whip-zoom and a flash-zoom in place of
the skit's white wipe and black gap, punch-ins on the key words, big one-phrase captions, and a zoom-through into
the poster. Writes:
  media/fr/fNNNN.jpg   every frame of the skit (true colours: the skit is untagged HD, i.e. BT.709)
  media/poster.png     the session poster for the end card
  media/cut.js, cut.json   per-frame picture moves, caption phrases, end card timing
"""
import os, sys, json, subprocess, shutil, cv2, numpy as np
SRC, POSTER = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media"); FPS = 30
N = 418                      # frames of the skit that are used (its last frame, 418, is black)
T0 = N / FPS                 # the end card starts here
VO_AT = T0 + 0.45            # voiceover starts once the poster has landed
VO_SPEED = 1.12              # the voiceover is played a little faster (pitch kept); the take itself is 4.6 s
VO_LEN = 4.6 / VO_SPEED
DUR = round((VO_AT + VO_LEN + 1.15) * FPS) / FPS

shutil.rmtree(os.path.join(M, "fr"), ignore_errors=True); os.makedirs(os.path.join(M, "fr"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-frames:v", str(N + 1),
                "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc,format=yuvj444p",
                "-q:v", "1", os.path.join(M, "fr", "f%04d.jpg")], check=True)

# ---- the skit's own joins (it arrives already edited)
#   31-42    white ink wipe, group shot -> interview       replaced by a whip-zoom (30 held going out, 43 held coming in)
#   104-120  laptop zoom into the title card               kept
#   199-209  black, then 210-216 fade up into the answer   title card held, then a flash-zoom; the faded frames are lifted
#   342-348  slide to the third speaker                    kept
def luma(n): return float(cv2.cvtColor(cv2.imread(os.path.join(M, "fr", "f%04d.jpg" % (n + 1))), cv2.COLOR_BGR2GRAY).mean())
ref = luma(217); GAIN = {n: float(np.clip(ref / max(luma(n), 1), 1, 3.2)) for n in range(210, 217)}

C = (540, 960); FACE2 = (700, 880); FACE3 = (458, 1030)       # frame centre, the answering speaker, the third speaker
eo = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
PUNCH = [dict(a=252, b=270, amt=0.20, at=FACE2, col="#fff"),   # "CHEATING"
         dict(a=304, b=336, amt=0.24, at=FACE2, col="#F7941D"),  # "CREATIVITY"
         dict(a=393, b=417, amt=0.17, at=FACE3, col="#F7941D")]  # "AI BAITHAK"
SHAKE = [(9, -6), (-7, 5), (5, -3), (-3, 2), (1, -1)]
frames = []
for n in range(N):
    s, sc, o, tx, ty, bl, br, fl, flc = n, 1.0, C, 0, 0, 0.0, 1.0, 0.0, "#fff"
    grade = 1 if (n <= 103 or n >= 210) else 0
    if n <= 30:                                   # hook: drops in from a zoom, then creeps
        k = 1 - eo(n / 8); sc = 1 + 0.30 * k + 0.035 * n / 30; bl = 12 * k
    elif n <= 35:                                 # whip out
        s = 30; p = (n - 30) / 5; sc = 1.035 + 0.75 * p * p; bl = 22 * p
    elif n <= 120:                                # whip in, then a slow push through the interview
        s = max(n, 43); k = 1 - eo((n - 35) / 8); push = 0.05 * min(1, max(0, (n - 43) / 60))
        if n > 112: push *= 1 - (n - 112) / 8
        sc = 1 + 0.65 * k + push; bl = 20 * k; fl = [0.4, 0.22, 0.08][n - 36] if n < 39 else 0
    elif n <= 198: pass                           # title card, untouched
    elif n <= 209:                                # title card held over the black gap, then thrown forward
        s = 198; p = max(0, (n - 203) / 6); sc = 1 + 0.02 * (n - 198) / 5 + 0.7 * p * p; bl = 18 * p
    else:
        k = 1 - eo((n - 209) / 9); br = GAIN.get(n, 1.0)
        fl = {210: 0.92, 211: 0.72, 212: 0.5, 213: 0.3, 214: 0.15, 215: 0.05}.get(n, 0)
        sc = 1 + 0.5 * k + 0.04 * min(1, (n - 217) / 124 if n > 217 else 0) + (0.03 * (n - 349) / 68 if n > 349 else 0)
        bl = 14 * k
        for P in PUNCH:
            if P["a"] <= n <= P["b"] + 4:
                w = eo((n - P["a"] + 1) / 3) if n <= P["b"] else 1 - eo((n - P["b"]) / 4)
                if P["b"] == N - 1: w = eo((n - P["a"] + 1) / 3)
                sc += P["amt"] * w + (0.03 * (n - P["a"]) / max(1, P["b"] - P["a"]) if n <= P["b"] else 0)
                o = (C[0] + (P["at"][0] - C[0]) * w, C[1] + (P["at"][1] - C[1]) * w)
                i = n - P["a"]
                if i < len(SHAKE): tx, ty = SHAKE[i]
                if i < 3: fl, flc = [0.2, 0.11, 0.04][i], P["col"]
    frames.append(dict(s=s, sc=round(sc, 4), ox=round(o[0], 1), oy=round(o[1], 1), tx=tx, ty=ty, bl=round(bl, 2), br=round(br, 3), fl=fl, flc=flc, g=grade))

# ---- captions: one phrase at a time (seconds). k: 0 plain, 1 = has an orange word, "box" phrases get a block and a sub-line
CAPS = [
    dict(t=1.46, e=2.04, w="ABDULLAH BHAI,"),
    dict(t=2.04, e=2.30, w="AAP SE EK"),
    dict(t=2.30, e=2.76, w="<b>QUESTION</b> THA"),
    dict(t=2.78, e=3.48, w="JI, <b>POOCHEIN</b>"),
    dict(t=7.02, e=7.88, w="JISAY NAHI AATA,"),
    dict(t=7.88, e=8.40, w="WO TO ISAY"),
    dict(t=8.40, e=9.02, box="ink", w="CHEATING", sub="KEHTAY HAIN", st=8.74),
    dict(t=9.04, e=9.42, w="AUR JISAY"),
    dict(t=9.42, e=9.80, w="AATA HAI,"),
    dict(t=9.80, e=10.12, w="WO ISAY"),
    dict(t=10.12, e=11.25, box="orange", w="CREATIVITY", sub="KEHTAY HAIN", st=10.62),
    dict(t=12.20, e=12.86, w="AUR YE <b>ART</b>"),
    dict(t=12.86, e=13.10, w="AAP KO"),
    dict(t=13.10, e=T0 + 0.1, box="orange", w="AI BAITHAK", sub="SIKHATA HAI", st=13.54),
]
HOOK = [["EK", 0.10], ["SAWAAL", 0.33], ["HAI…", 0.60]]
TAG = [[1.55, 3.42], [7.25, T0 - 0.05]]
# The voiceover, word by word (seconds from the start of the take), shown as the caption under the poster.
VO_LINES = [
    [["Join", 0.00], ["AI", 0.44], ["Baithak", 0.74], ["Session", 1.30], ["9,", 1.76]],
    [["happening", 2.36], ["on", 2.84], ["26th", 3.20, 1], ["December", 3.96, 1]],
]

# ---- poster: trim the screenshot's grey edge, black out its rounded corners, enlarge to 960 px wide, sharpen a little
im = cv2.imread(POSTER, cv2.IMREAD_COLOR)[4:-4, 4:-4]
h, w = im.shape[:2]; mask = np.zeros((h, w), np.uint8)
cv2.rectangle(mask, (16, 0), (w - 17, h - 1), 255, -1); cv2.rectangle(mask, (0, 16), (w - 1, h - 17), 255, -1)
for cx, cy in ((16, 16), (w - 17, 16), (16, h - 17), (w - 17, h - 17)): cv2.circle(mask, (cx, cy), 16, 255, -1)
im[mask == 0] = 0
PW = 960; PH = round(h * PW / w)
big = cv2.resize(im, (PW, PH), interpolation=cv2.INTER_LANCZOS4)
big = cv2.addWeighted(big, 1.45, cv2.GaussianBlur(big, (0, 0), 1.3), -0.45, 0)
cv2.imwrite(os.path.join(M, "poster.png"), big)

VO_LINES = [[[w[0], round(w[1] / VO_SPEED, 3)] + w[2:] for w in l] for l in VO_LINES]
cut = dict(fps=FPS, n=N, t0=T0, dur=DUR, voAt=VO_AT, voSpeed=VO_SPEED, voLen=VO_LEN, frames=frames, caps=CAPS, hook=HOOK, tag=TAG, voLines=VO_LINES, poster=[PW, PH],
           punch=[[P["a"] / FPS, P["b"] / FPS] for P in PUNCH])
json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
print("skit %.2fs + end card %.2fs = %.2fs; fade gains %s" % (T0, DUR - T0, DUR, {k: round(v, 2) for k, v in GAIN.items()}))
