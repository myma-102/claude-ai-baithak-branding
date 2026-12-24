"""Venue partners reel: every place that has hosted an AI Baithak, once each, with a voiceover, ending on an ask.

  python3 cut.py <footage dir> <yunet.onnx>

<footage dir> holds the clips named in SHOTS (downloaded from the Drive folders) and col_*.jpg, one picture from each
session, for the collage behind the opening lines. Venue names, session numbers and dates are the ones on
ai-baithak.com; the reel starts at Session 2 (Kitab Ghar) and Session 1 is left out, as the organiser asked. Shots are the ones that show something happening:
people working on laptops, a speaker with the room, someone presenting.

The reel follows the voiceover (VO below: one sentence per part, with where it sits in the recorded take). Each part
starts on a beat of the 120 BPM music (a beat every 0.5 s) and its sentence starts a tenth of a second later.

Writes media/sNN/fNNNN.jpg (each shot as 1080x1920 frames), media/col/N.jpg, media/cut.js and media/cut.json.
Venue labels sit in the top of the frame; every shot is cropped (and pushed in if needed) so no face is under them.
"""
import os, sys, json, subprocess, shutil, cv2, numpy as np
SRC, YUNET = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media"); FPS = 30; BEAT = 0.5
ZONE = 560            # labels live above this line (px from the top of the 1920 frame)

VENUES = [
    dict(n=1, name=["KITAB GHAR"], pill="SESSION 2", meta="14 JUN", sub="Build your first app with AI"),
    dict(n=2, name=["SKILL TRAINING", "CENTER"], pill="SESSION 3", meta="5 JUL", sub="Nazimabad · communicating with AI"),
    dict(n=3, name=["ISLAMIC", "LEARNING CENTER"], pill="SESSION 4", meta="26 JUL", sub="Beyond prompting: loop engineering"),
    dict(n=4, name=["COLABS"], pill="SESSIONS 5, 7 & 8", meta="AUG · OCT · DEC", sub="DHA Phase 5 · hosted us three times"),
    dict(n=5, name=["UNIVERSITY", "OF KARACHI"], pill="SESSION 6", meta="3 SEP", sub="Beyond ChatGPT · with ACS UoK"),
    dict(n=6, name=["EXPO CENTER", "KARACHI"], pill="YOUTH SUMMIT", meta="29 SEP", sub="Our stall at the Karachi Youth Summit"),
    dict(n=7, name=["SZABIST"], pill="WORKSHOP", meta="29 OCT", sub="LinkedIn optimization"),
]
# venue, clip, start second, length in beats, quarter turns to stand it upright (0 = already upright)
SHOTS = [
    (1, "s2_0093.mp4", 4.5, 4, 0), (1, "s2_0018.mov", 1.0, 3, 2), (1, "s2_0057.mov", 12.0, 3, 2),
    (2, "s3_0681.mp4", 0.5, 4, 0), (2, "s3_0675.mp4", 1.0, 4, 0), (2, "s3_0681.mp4", 5.2, 4, 0),
    (3, "s4_0939.mp4", 10.6, 4, 0), (3, "s4_0942.mp4", 8.0, 4, 0), (3, "s4_0910.mp4", 0.5, 3, 0),
    (4, "co_8962.mov", 19.5, 5, 0), (4, "co_030.mov", 1.0, 4, 0), (4, "co_034.mov", 29.4, 4, 0),
    (5, "s6_2557.mov", 11.5, 3, 0), (5, "s6_2560.mov", 1.0, 3, 0), (5, "s6_2589.mov", 2.9, 3, 0),
    (6, "ky_603.mov", 1.0, 4, 0), (6, "ky_611.mov", 4.0, 3, 0), (6, "ky_606.mov", 0.4, 3, 0),
    (7, "sz_182.mov", 4.5, 4, 0), (7, "sz_185.mov", 8.8, 3, 0),
]
INTRO = 12            # beats of hook before the first venue (the door opens on beat 12, at 6.0 s)
TAIL = dict(wall=6, next=5, ask=11, end=6)        # beats: the list of venues, the coming venue, the ask, the end card
# The voiceover (ElevenLabs, voice "Aakif"), sentence by sentence: key, which recording it is in (0 = the full take,
# 1 = the later take of the three numbered-session lines, 2 = the take of the reworded opening and closing lines), the first and last
# sound of the sentence in that recording (seconds), and the text. The times are measured from the recordings
# themselves (the silences between sentences), not taken from the word timings ElevenLabs returns, which run
# 0.1-0.2 s late and cut into the words.
VO = [
    ("h1", 2, 0.080, 2.620, "Karachi's AI builders keep filling rooms."),
    ("h2", 2, 3.060, 4.605, "Here are the venues that hosted us."),
    ("v1", 1, 3.810, 8.005, "Session two, Kitab Ghar: everyone built their first app with AI."),
    ("v2", 1, 8.525, 13.925, "Session three, the Skill Training Center in Nazimabad: we learned how to communicate with AI."),
    ("v3", 1, 14.445, 19.410, "Session four, the Islamic Learning Center: beyond prompting, into loop engineering."),
    ("v4", 0, 21.495, 27.495, "Colabs hosted us three times: building with Claude, our first AI agents, and beyond vibe coding."),
    ("v5", 0, 27.885, 31.905, "At the University of Karachi, we filled a lecture hall for Beyond ChatGPT."),
    ("v6", 0, 32.280, 36.845, "At the Karachi Youth Summit in Expo Center, our stall invited students to build with us."),
    ("v7", 0, 37.105, 40.010, "And at SZABIST, a workshop on LinkedIn optimization."),
    ("wall", 2, 13.470, 15.190, "Seven venues, and counting."),
    ("next", 0, 43.340, 45.350, "Next is WorkMore, at The Pavilion."),
    ("ask", 0, 45.685, 47.255, "After that, it could be yours."),
    ("ask2", 0, 47.565, 50.545, "A room for forty people and a projector is all we ask."),
    ("end", 0, 50.935, 52.230, "Become a venue partner."),
]
# what surrounds each sentence in its recording (seconds of silence before and after), so the cut stays inside it
QUIET = {"v1": (0.54, 0.52), "v2": (0.52, 0.52), "v3": (0.52, 0.51), "h1": (0.08, 0.44), "h2": (0.44, 0.55), "wall": (0.36, 0.43),
         "v7": (0.26, 0.34), "next": (0.48, 0.33)}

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
    rec = dict(i=i, v=v, clip=clip, f0=int(round(beat * BEAT * FPS)), n=n); beat += beats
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
    ymin = float(min(tops)) if tops else 9999
    c0 = max(0, min((H - 1920) // 2, int(ymin - ZONE)))                  # crop window: as centred as the faces allow
    z = 1.0 if ymin - c0 >= ZONE else float(min(1.3, ZONE / max(1.0, ymin - c0)))   # still under the label: push in from the top edge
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

# collage behind the opening lines: one picture per session, in three loose columns
os.makedirs(os.path.join(M, "col"))
cols = sorted(f for f in os.listdir(SRC) if f.startswith("col_"))
for k, f in enumerate(cols):
    im = cv2.imread(os.path.join(SRC, f)); h, w = im.shape[:2]; sc = 900 / min(w, h)
    cv2.imwrite(os.path.join(M, "col", "%d.jpg" % k), cv2.resize(im, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])

END = venues[-1]["f1"]                                # typography takes over here
fb = lambda beats: int(round(beats * BEAT * FPS))
wall = [END, END + fb(TAIL["wall"])]; nxt = [wall[1], wall[1] + fb(TAIL["next"])]; ask = [nxt[1], nxt[1] + fb(TAIL["ask"])]; end = [ask[1], ask[1] + fb(TAIL["end"])]
# when each sentence is heard in the reel: its first sound comes 0.15 s after its part begins
LEAD = 0.15
at = dict(h1=0.3, h2=3.3, wall=wall[0] / FPS + LEAD, next=nxt[0] / FPS + LEAD, ask=ask[0] / FPS + LEAD, ask2=ask[0] / FPS + 1.94, end=end[0] / FPS + LEAD)
for V in venues: at["v%d" % V["n"]] = V["f0"] / FPS + LEAD
vo, prev = [], 0
for k, (key, src, a0, a1, text) in enumerate(VO):
    t = at[key]
    assert t >= prev + 0.15, "voiceover line %s would start before the previous one has finished" % key
    same = lambda j: 0 <= j < len(VO) and VO[j][1] == src
    before, after = QUIET.get(key) or (a0 - (VO[k - 1][3] if same(k - 1) else 0.0), (VO[k + 1][2] - a1) if same(k + 1) else 0.25)
    vo.append(dict(key=key, src=src, a0=a0, a1=a1, before=round(before, 3), after=round(after, 3), t=round(t, 3), text=text)); prev = t + (a1 - a0)
    part_end = {"h2": INTRO * BEAT, "wall": wall[1] / FPS, "next": nxt[1] / FPS, "ask2": ask[1] / FPS}.get(key) or (venues[int(key[1]) - 1]["f1"] / FPS if key[0] == "v" else None)
    if part_end:
        assert prev <= part_end - 0.1, "voiceover line %s runs past the end of its part" % key
        print("  %-5s heard %.2f-%.2f, its part ends %.2f (%.2f s of quiet before the cut)" % (key, t, prev, part_end, part_end - prev))
cut = dict(fps=FPS, shots=shots, venues=venues, intro=INTRO * 15, h2=int(round((at["h2"] - 0.2) * FPS)), collage=len(cols), wall=wall, next=nxt, ask=ask, end=end,
           ask2=int(round(vo[-2]["t"] * FPS)), hit=end[0] + fb(1), frames=end[1], dur=end[1] / FPS, vo=vo)
json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
print("venues end %.2fs, total %.2fs" % (END / FPS, cut["dur"]))
