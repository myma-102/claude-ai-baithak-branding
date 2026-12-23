"""Venue partners reel: every place that has hosted an AI Baithak, once each, ending on an ask for the next venue.

  python3 cut.py <footage dir> <yunet.onnx>

<footage dir> holds the clips named in SHOTS (downloaded from the Drive folders) and s1.jpg (the Session 1 photo
from the website, the only picture of that day). Venue names, sessions and dates are the ones on ai-baithak.com.
The cut is on the beat of the 120 BPM track (a beat every 0.5 s; see audio.py), so every time here is in beats.

Writes media/sNN/fNNNN.jpg (each shot as 1080x1920 frames), media/s1.jpg, media/cut.js and media/cut.json.
Venue labels sit in the top of the frame; every shot is cropped (and pushed in if needed) so no face is under them.
"""
import os, sys, json, subprocess, shutil, cv2, numpy as np
SRC, YUNET = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media"); FPS = 30; BEAT = 0.5
ZONE = 560            # labels live above this line (px from the top of the 1920 frame)

VENUES = [
    dict(n=1, name=["QUEETA", "HOTEL"], chip="SESSION 1 · 24 MAY", sub="Where it started: five people, one table"),
    dict(n=2, name=["KITAB GHAR"], chip="SESSION 2 · 14 JUN", sub="Build your first app with AI"),
    dict(n=3, name=["SKILL TRAINING", "CENTER"], chip="SESSION 3 · 5 JUL", sub="Nazimabad"),
    dict(n=4, name=["ISLAMIC", "LEARNING CENTER"], chip="SESSION 4 · 26 JUL", sub="Beyond prompting"),
    dict(n=5, name=["COLABS"], chip="SESSIONS 5, 7 & 8", sub="DHA Phase 5 · hosted us three times"),
    dict(n=6, name=["UNIVERSITY", "OF KARACHI"], chip="SESSION 6 · 3 SEP", sub="Beyond ChatGPT · with ACS UoK"),
    dict(n=7, name=["EXPO CENTER", "KARACHI"], chip="KARACHI YOUTH SUMMIT · 29 SEP", sub="Our stall at the summit"),
    dict(n=8, name=["SZABIST"], chip="WORKSHOP · 29 OCT", sub="LinkedIn optimization"),
]
# venue, clip, start second, length in beats, quarter turns to stand it upright (0 = already upright)
SHOTS = [
    (1, "s1.jpg", 0, 5, 0),
    (2, "s2_0093.mp4", 4.5, 3, 0), (2, "s2_0079.mov", 3.0, 3, 2),
    (3, "s3_0707.mp4", 4.0, 3, 0), (3, "s3_0678.mp4", 0.5, 3, 0),
    (4, "s4_0906.mp4", 0.12, 3, 0), (4, "s4_0939.mp4", 10.6, 3, 0),
    (5, "co_8962.mov", 19.5, 4, 0), (5, "co_030.mov", 1.0, 4, 0), (5, "co_034.mov", 29.4, 4, 0),
    (6, "s6_2557.mov", 11.5, 3, 0), (6, "s6_2560.mov", 1.0, 2, 0),
    (7, "ky_603.mov", 1.0, 2, 0), (7, "ky_606.mov", 0.4, 2, 0),
    (8, "sz_182.mov", 4.5, 4, 0), (8, "sz_185.mov", 8.8, 3, 0),
]
INTRO = 8             # beats of hook before the first venue (the door opens on beat 8)

def run(*a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)
def probe(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation", "-of", "json", f], capture_output=True, text=True).stdout
    s = json.loads(o)["streams"][0]; w, h = s["width"], s["height"]
    rot = [x["rotation"] for x in s.get("side_data_list") or [] if "rotation" in x]
    if rot and abs(int(float(rot[0]))) == 90: w, h = h, w
    return w, h

det = cv2.FaceDetectorYN_create(YUNET, "", (540, 960), 0.6, 0.3, 200)
shutil.rmtree(M, ignore_errors=True); os.makedirs(M)
shots, beat = [], INTRO
for i, (v, clip, ss, beats, turn) in enumerate(SHOTS):
    n = int(round(beats * BEAT * FPS)); d = os.path.join(M, "s%02d" % i); src = os.path.join(SRC, clip)
    rec = dict(i=i, v=v, clip=clip, f0=int(round(beat * BEAT * FPS)), n=n, photo=clip.endswith(".jpg")); beat += beats
    if rec["photo"]:
        shutil.copy(src, os.path.join(M, "s1.jpg")); shots.append(rec); continue
    os.makedirs(d)
    w, h = probe(src)
    if turn: w, h = h, w
    H = max(1920, int(round(h * 1080 / w / 2)) * 2)                      # height once the clip is 1080 wide
    pre = ("transpose=%d," % turn if turn else "") + "fps=30,scale=1080:%d:flags=lanczos" % H
    # where are the faces? (five frames across the shot, at full 1080-wide size)
    tops = []
    for k in range(5):
        tmp = os.path.join(M, "_p.jpg"); run("-ss", str(ss + k * (n / FPS) / 4.01), "-i", src, "-frames:v", "1", "-vf", pre, "-q:v", "3", tmp)
        im = cv2.imread(tmp); det.setInputSize((540, H // 2)); _, f = det.detect(cv2.resize(im, (540, H // 2)))
        tops += [a[1] * 2 for a in (f if f is not None else []) if a[3] * 2 >= 34]
    os.remove(tmp)
    ymin = min(tops) if tops else 9999
    c0 = max(0, min((H - 1920) // 2, int(ymin - ZONE)))                  # crop window: as centred as the faces allow
    z = 1.0 if ymin - c0 >= ZONE else min(1.3, ZONE / max(1.0, ymin - c0))   # still under the label: push in from the top edge
    W2 = int(round(1080 * z / 2)) * 2; H2 = int(round(1920 * z / 2)) * 2
    sharp = ",unsharp=5:5:0.6:5:5:0.0" if w < 1000 else ",unsharp=5:5:0.3:5:5:0.0"
    vf = pre + ",crop=1080:1920:0:%d,scale=%d:%d:flags=lanczos,crop=1080:1920:%d:0%s,scale=out_color_matrix=bt601:out_range=pc,format=yuvj444p" % (c0, W2, H2, (W2 - 1080) // 2, sharp)
    run("-ss", str(ss), "-i", src, "-frames:v", str(n + 2), "-vf", vf, "-q:v", "1", os.path.join(d, "f%04d.jpg"))
    got = len(os.listdir(d)); rec.update(src=[w, h], top=int(ymin) if tops else None, crop=c0, zoom=round(z, 3), got=got, clear=int((ymin - c0) * z) if tops else None)
    shots.append(rec)
    print("%2d v%d %-13s %4dx%-4d faces from y=%s crop %d zoom %.2f -> clear to %s %s" % (i, v, clip, w, h, rec["top"], c0, z, rec["clear"], "" if (rec["clear"] or 9999) >= ZONE - 2 else "  <-- FACE UNDER LABEL"))

venues = []
for V in VENUES:
    mine = [s for s in shots if s["v"] == V["n"]]
    venues.append(dict(V, f0=mine[0]["f0"], f1=mine[-1]["f0"] + mine[-1]["n"]))
END = venues[-1]["f1"]                                # typography takes over here
b = lambda x: END + int(round(x * BEAT * FPS))        # beats after the last venue -> frame
cut = dict(fps=FPS, shots=shots, venues=venues, intro=INTRO * 15, wall=[END, b(5)], nine=[b(5), b(8)], ten=[b(8), b(14)], end=[b(14), b(20)],
           hit=b(14) + 21, frames=b(20), dur=b(20) / FPS)
json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
print("venues end %.2fs, total %.2fs" % (END / FPS, cut["dur"]))
