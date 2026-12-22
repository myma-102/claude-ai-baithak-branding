"""Prepares the edit:  python3 prep.py <original skit .mp4> <session poster image> <voiceover .mp3>

The skit is kept as it is (picture and sound). This writes what the overlay page needs:
  media/cut.js, media/cut.json   caption words with their times, end card timing, voiceover word times
  media/poster.png               the session poster for the end card (screenshot edge trimmed, 1000 px wide)
  media/pv/fNNNN.jpg             quarter-size frames of the skit, only for previews (render.js stills)
"""
import os, sys, json, subprocess, shutil, cv2, numpy as np
SRC, POSTER, VO = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media")
FPS = 30
SKIT_FRAMES = 419                    # the skit: 13.97 s
T0 = SKIT_FRAMES / FPS               # end card starts on the frame after the last word
VO_AT = T0 + 0.30                    # voiceover starts here
DUR = round((T0 + 6.0) * FPS) / FPS  # voiceover ends 4.6 s in; the card holds a little over a second

# What is said, word by word (seconds). Third field marks the word that gets the orange box.
CAPS = [
    dict(t0=1.46, t1=2.74, words=[["Abdullah", 1.46], ["bhai,", 1.90], ["aap", 2.04], ["se", 2.16], ["ek", 2.22], ["question", 2.30], ["tha", 2.58]]),
    dict(t0=2.78, t1=3.50, words=[["Ji,", 2.78], ["poochein", 3.26]]),
    dict(t0=7.02, t1=8.99, words=[["Jisay", 7.02], ["nahi", 7.46], ["aata,", 7.66], ["wo", 7.88], ["to", 8.08], ["isay", 8.22], ["CHEATING", 8.40, 1], ["kehtay", 8.74], ["hain", 8.94]]),
    dict(t0=9.02, t1=11.25, words=[["Aur", 9.04], ["jisay", 9.18], ["aata", 9.42], ["hai,", 9.70], ["wo", 9.80], ["isay", 9.94], ["CREATIVITY", 10.12, 1], ["kehtay", 10.62], ["hain", 10.90]]),
    dict(t0=12.10, t1=T0, words=[["Aur", 12.20], ["ye", 12.50], ["art", 12.62], ["aap", 12.86], ["ko", 13.00], ["AI BAITHAK", 13.10, 1], ["sikhata", 13.54], ["hai", 13.86]]),
]
# The small Session 9 tag at the top is hidden while the skit's own title card is on screen.
TAG = [[0.25, 3.45], [6.75, T0]]
# The voiceover, word by word (seconds from the start of the take), shown as the caption under the poster.
VO_LINES = [
    [["Join", 0.00], ["AI", 0.44], ["Baithak", 0.74], ["Session", 1.30], ["9,", 1.76]],
    [["happening", 2.36], ["on", 2.84], ["26th", 3.20, 1], ["December", 3.96, 1]],
]

def run(*a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)

shutil.rmtree(os.path.join(M, "end"), ignore_errors=True)
shutil.rmtree(os.path.join(M, "pv"), ignore_errors=True); os.makedirs(os.path.join(M, "pv"))
run("-i", SRC, "-vf", "scale=270:480", "-q:v", "5", os.path.join(M, "pv", "f%04d.jpg"))
# poster: trim the screenshot's grey edge, black out its rounded corners (the poster's own background is black),
# enlarge to 1000 px wide and sharpen a little
im = cv2.imread(POSTER, cv2.IMREAD_COLOR)[4:-4, 4:-4]
h, w = im.shape[:2]; mask = np.zeros((h, w), np.uint8)
cv2.rectangle(mask, (16, 0), (w - 17, h - 1), 255, -1); cv2.rectangle(mask, (0, 16), (w - 1, h - 17), 255, -1)
for cx, cy in ((16, 16), (w - 17, 16), (16, h - 17), (w - 17, h - 17)): cv2.circle(mask, (cx, cy), 16, 255, -1)
im[mask == 0] = 0
PW = 1000; PH = round(h * PW / w)
big = cv2.resize(im, (PW, PH), interpolation=cv2.INTER_LANCZOS4)
big = cv2.addWeighted(big, 1.45, cv2.GaussianBlur(big, (0, 0), 1.3), -0.45, 0)
cv2.imwrite(os.path.join(M, "poster.png"), big)

cut = dict(fps=FPS, t0=T0, dur=DUR, voAt=VO_AT, voLines=VO_LINES, caps=CAPS, tag=TAG, skitFrames=SKIT_FRAMES, poster=[PW, PH])
json.dump(cut, open(os.path.join(M, "cut.json"), "w"), indent=1)
open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
print("skit %.2fs + end card %.2fs = %.2fs" % (T0, DUR - T0, DUR))
