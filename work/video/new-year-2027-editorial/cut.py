"""New Year reel, the editorial one, cut to a given song:  python3 cut.py <a|b> <footage dir> <yunet.onnx>

Two cuts of the same design, each laid on the bars of its own audio (the audio is used whole, from its start, so the
same sound can be picked for the reel in Instagram and still line up):
  a  a 25.7 s clip: bars of 2.356 s from 0.64 s, the chorus arrives at 19.49 s. 2026 in four lines, what comes next in
     four lines, then 2026 turns to 2027 exactly as the chorus arrives, and the end card.
  b  a 29 s clip at 108 BPM: bars of 2.222 s from 3.09 s. 2026 in six lines, the year turns on the bar at 11.98 s,
     2027 in six lines, and the end card.

<footage dir> holds the clips named below (from the Drive folders of the sessions; the two me*.mov clips are the
organiser's own). The figures are the ones on ai-baithak.com. The end card only says that Session 10 is coming in
January. Lines sit centred in the top of the frame; every shot is cropped (and pushed in if needed) so no face is under them.

Writes media/<a|b>/sNN/fNNNN.jpg (each shot as 1080x1920 frames), media/<a|b>/cut.js and cut.json.
"""
import os, sys, json, subprocess, shutil, cv2
V, SRC, YUNET = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media", V); FPS = 30
ZONE1, ZONE2 = 600, 700   # the centred lines end above this line (px from the top of the 1920 frame): one line of headline, or two

def grid(t0, bar): return lambda k: t0 + bar * k          # time of bar k (halves and quarters allowed: 2.5 = third beat of bar 2)
if V == "a":
    T = grid(0.64, 2.3562); DUR = 25.667
    # start, end (seconds), era, headline lines, caption, [clip, start second, where it ends] ...
    PARTS = [
        (0.0, T(1), 0, ["<b>2026</b>"], "The year AI Baithak began", [("613.mov", 0.5, T(0.5)), ("187.mov", 4.5, T(1))]),
        (T(1), T(2), 0, ["<b>9</b> SESSIONS"], "May to December", [("110.mp4", 5.0, T(1.5)), ("424.mp4", 11.0, T(2))]),
        (T(2), T(3), 0, ["<b>9</b> VENUES"], "all across Karachi", [("549.mov", 2.6, T(2.5)), ("600.mov", 3.5, T(3))]),
        (T(3), T(4), 0, ["<b>ELEVEN</b>", "AFTERNOONS"], "free, every time", [("488.mp4", 15.3, T(3.5)), ("562.mov", 6.0, T(4))]),
        (T(4), T(5), 1, ["<b>MORE</b> SESSIONS."], "more afternoons to build", [("555.mov", 8.0, T(4.5)), ("758.mov", 6.0, T(5))]),
        (T(5), T(6), 1, ["<b>MORE</b> TEACHING."], "learn by building", [("me030.mov", 0.4, T(6))]),
        (T(6), T(7), 1, ["<b>MORE</b>", "COMMUNITY WORK."], "for Karachi's students", [("503.mp4", 6.4, T(6.5)), ("761.mov", 2.6, T(7))]),
        (T(7), T(7.5), 1, ["WE'LL <b>SHOW UP</b>", "EVEN MORE."], None, [("429.mp4", 24.0, T(7.5))]),
    ]
    CARD = dict(t0=T(7.5), hit=T(8), t1=T(9), clip=("me034.mov", 26.0)); END = T(9)
else:
    T = grid(3.09, 2.2222); DUR = 29.0
    PARTS = [
        (0.0, T(0), 0, ["<b>2026</b>"], "Our first year.", [("613.mov", 1.0, T(-0.5)), ("555.mov", 12.0, T(0))]),
        (T(0), T(1), 0, ["<b>9</b> SESSIONS"], "since May", [("417.mp4", 2.5, T(0.5)), ("110.mp4", 5.0, T(1))]),
        (T(1), T(2), 0, ["<b>9</b> VENUES"], "across Karachi", [("424.mp4", 14.5, T(1.5)), ("549.mov", 2.6, T(2))]),
        (T(2), T(2.5), 0, ["<b>1</b> WORKSHOP"], "at SZABIST", [("187.mov", 4.5, T(2.5))]),
        (T(2.5), T(3), 0, ["<b>1</b> YOUTH SUMMIT"], "Expo Center, Karachi", [("758.mov", 0.5, T(3))]),
        (T(3), T(3.5), 0, ["<b>ELEVEN</b> AFTERNOONS"], "all free, all in person", [("600.mov", 20.0, T(3.5))]),
        (T(5), T(6), 1, ["<b>MORE</b> SESSIONS."], None, [("555.mov", 8.0, T(5.5)), ("488.mp4", 15.3, T(6))]),
        (T(6), T(7), 1, ["<b>MORE</b> TEACHING."], None, [("me030.mov", 0.4, T(7))]),
        (T(7), T(8), 1, ["<b>MORE</b> COMMUNITY WORK."], None, [("503.mp4", 6.4, T(7.5)), ("761.mov", 2.6, T(8))]),
        (T(8), T(8.5), 1, ["WE'LL <b>GROW</b> MORE."], None, [("758.mov", 6.0, T(8.5))]),
        (T(8.5), T(9), 1, ["WE'LL <b>SHOW UP</b> MORE."], None, [("429.mp4", 24.0, T(9))]),
        (T(9), T(10), 1, ["WE'LL <b>DO MORE</b>", "FOR OUR COMMUNITY."], None, [("630.mov", 5.6, T(9.5)), ("me034.mov", 27.4, T(10))]),
    ]
    CARD = dict(t0=T(3.5), hit=T(4), t1=T(5), clip=("429.mp4", 20.0)); END = T(10)
fr = lambda t: int(round(t * FPS))

def run(*a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)
def probe(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation", "-of", "json", f], capture_output=True, text=True).stdout
    s = json.loads(o)["streams"][0]; w, h = s["width"], s["height"]
    rot = [x["rotation"] for x in s.get("side_data_list") or [] if "rotation" in x]
    if rot and abs(int(float(rot[0]))) == 90: w, h = h, w
    return w, h

det = cv2.FaceDetectorYN_create(YUNET, "", (540, 960), 0.6, 0.3, 200)
shutil.rmtree(M, ignore_errors=True); os.makedirs(M)
shots, parts = [], []
def shot(part, clip, ss, f0, f1, safe=True, ZONE=ZONE1):
    n = f1 - f0; i = len(shots); d = os.path.join(M, "s%02d" % i); src = os.path.join(SRC, clip); os.makedirs(d)
    w, h = probe(src)
    H = max(1920, int(round(h * 1080 / w / 2)) * 2)                      # height once the clip is 1080 wide
    pre = "fps=30,scale=1080:%d:flags=lanczos" % H
    tops = []                                                            # where are the faces? (five frames across the shot)
    for k in range(5):
        tmp = os.path.join(M, "_p.jpg"); run("-ss", str(ss + k * (n / FPS) / 4.01), "-i", src, "-frames:v", "1", "-vf", pre, "-q:v", "3", tmp)
        im = cv2.imread(tmp); det.setInputSize((540, H // 2)); _, fc = det.detect(cv2.resize(im, (540, H // 2)))
        tops += [a[1] * 2 for a in (fc if fc is not None else []) if a[3] * 2 >= 34]
    os.remove(tmp)
    ymin = float(min(tops)) if tops and safe else 9999
    c0 = max(0, min((H - 1920) // 2, int(ymin - ZONE)))                  # crop window: as centred as the faces allow
    z = 1.0 if ymin - c0 >= ZONE else float(min(1.3, ZONE / max(1.0, ymin - c0)))   # still under the lines: push in from the top edge
    W2 = int(round(1080 * z / 2)) * 2; H2 = int(round(1920 * z / 2)) * 2
    sharp = ",unsharp=5:5:0.6:5:5:0.0" if w < 1000 else ",unsharp=5:5:0.3:5:5:0.0"
    vf = pre + ",crop=1080:1920:0:%d,scale=%d:%d:flags=lanczos,crop=1080:1920:%d:0%s,scale=out_color_matrix=bt601:out_range=pc,format=yuvj444p" % (c0, W2, H2, (W2 - 1080) // 2, sharp)
    run("-ss", str(ss), "-i", src, "-frames:v", str(n + 6), "-vf", vf, "-q:v", "1", os.path.join(d, "f%04d.jpg"))
    got = len(os.listdir(d)); clear = int((ymin - c0) * z) if tops and safe else None
    assert got >= n, "%s is too short for its shot (%d of %d frames)" % (clip, got, n)
    shots.append(dict(i=i, part=part, clip=clip, f0=f0, n=n, got=got, zoom=round(z, 3), clear=clear))
    print("%2d part %-2s %-10s %5.2fs-%5.2fs faces from y=%s zoom %.2f -> clear to %s %s" % (i, part, clip, f0 / FPS, f1 / FPS, int(ymin) if tops and safe else None, z, clear, "" if (clear or 9999) >= ZONE - 2 else "  <-- FACE UNDER THE LINES"))
for pi, (t0, t1, era, lines, cap, clips) in enumerate(PARTS):
    if fr(t0) == fr(CARD["t1"]) or (pi and fr(t0) != parts[-1]["f1"]):          # the year card sits in the gap: its backdrop is a shot of its own, blurred and dark
        shot("card", CARD["clip"][0], CARD["clip"][1], fr(CARD["t0"]), fr(CARD["t1"]), safe=False)
    f = fr(t0)
    for clip, ss, te in clips: shot(pi, clip, ss, f, fr(te), ZONE=ZONE2 if len(lines) > 1 else ZONE1); f = fr(te)
    assert f == fr(t1)
    parts.append(dict(f0=fr(t0), f1=fr(t1), era=era, lines=lines, cap=cap))
if not any(s["part"] == "card" for s in shots): shot("card", CARD["clip"][0], CARD["clip"][1], fr(CARD["t0"]), fr(CARD["t1"]), safe=False)
cut = dict(v=V, fps=FPS, shots=shots, parts=parts, card=[fr(CARD["t0"]), fr(CARD["hit"]), fr(CARD["t1"])], end=fr(END), frames=fr(DUR), dur=fr(DUR) / FPS)
json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
print("year card %.2fs, turns %.2fs, until %.2fs; end card %.2fs; total %.2fs" % (*[x / FPS for x in cut["card"]], cut["end"] / FPS, cut["dur"]))
