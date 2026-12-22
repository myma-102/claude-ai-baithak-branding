"""Prepares the edit:  python3 prep.py <original skit .mp4> <group clip .mov> <voiceover .mp3>

The skit is kept as it is (picture and sound). This writes what the overlay page needs:
  media/cut.js, media/cut.json   caption words with their times, end card timing, voiceover word times
  media/end/fNNNN.jpg            the clip behind the end card (1080 x 800, from the group shot)
  media/pv/fNNNN.jpg             quarter-size frames of the skit, only for previews (render.js stills)
"""
import os, sys, json, subprocess, shutil
SRC, GROUP, VO = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media")
FPS = 30
SKIT_FRAMES = 419                    # the skit: 13.97 s
T0 = SKIT_FRAMES / FPS               # end card starts on the frame after the last word
VO_AT = T0 + 0.27                    # voiceover starts here
DUR = round((T0 + 5.9) * FPS) / FPS  # voiceover ends 4.4 s in; the card holds a little over a second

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
# Voiceover words, seconds from the start of the take ("Join AI Baithak Session 9, happening on 26th December").
VO_WORDS = dict(join=0.0, ai=0.42, session=1.12, nine=1.52, happening=2.08, date=2.80, december=3.58, end=4.36)

GROUP_AT = 28.6                      # where the group shot is steady and wide
END_FRAMES = round((DUR - T0) * FPS) + 2

def run(*a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)

for d in ("end", "pv"):
    shutil.rmtree(os.path.join(M, d), ignore_errors=True); os.makedirs(os.path.join(M, d))
# group shot: portrait 1080 x 1920 after rotation; keep the band with the people and the sign above them
run("-ss", str(GROUP_AT), "-i", GROUP, "-frames:v", str(END_FRAMES), "-vf", "fps=30,scale=1080:1920,crop=1080:800:0:520,unsharp=5:5:0.4", "-q:v", "2", os.path.join(M, "end", "f%04d.jpg"))
run("-i", SRC, "-vf", "scale=270:480", "-q:v", "5", os.path.join(M, "pv", "f%04d.jpg"))

cut = dict(fps=FPS, t0=T0, dur=DUR, voAt=VO_AT, vo=VO_WORDS, caps=CAPS, tag=TAG, endFrames=END_FRAMES, skitFrames=SKIT_FRAMES)
json.dump(cut, open(os.path.join(M, "cut.json"), "w"), indent=1)
open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
print("skit %.2fs + end card %.2fs = %.2fs" % (T0, DUR - T0, DUR))
