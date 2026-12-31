"""New Year reel: 2026 in a countdown, then 2027.

  python3 cut.py <footage dir> <yunet.onnx>

<footage dir> holds the clips named in SHOTS (from the Drive folders of the sessions; the two me*.mov clips are the
organiser's own). The numbers on screen are the ones on ai-baithak.com: nine sessions, nine venues, one workshop
(SZABIST), one youth summit (Expo Center), eleven afternoons since May 2026; Session 10 is on Saturday 9 January 2027
at 1Comm, DHA Phase VII.

The reel is cut to the music (100 BPM, a beat every 18 frames): a dark, desaturated look back at 2026 with the
figures, a countdown 5-4-3-2-1 over quick moments of the year, a beat of black, then "2027" on the track's big hit
and the full-colour second half with what the community will do more of. Labels sit in the top of the frame; every
shot is cropped (and pushed in if needed) so no face is under them.

Writes media/sNN/fNNNN.jpg (each shot as 1080x1920 frames), media/cut.js and media/cut.json.
"""
import os, sys, json, subprocess, shutil, cv2
SRC, YUNET = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media"); FPS = 30; B = 18   # frames in a beat
ZONES = dict(count=600)   # labels live above this line (px from the top of the 1920 frame): the countdown numerals reach lower
ZONE_REST = 560
BOOM, ANTHEM, END, TOTAL = 30 * B, 34 * B, 62 * B, 69 * B     # 18.0 s, 20.4 s, 37.2 s, 41.4 s

# part, kind, first frame, label lines, [clip, start second, frames] ...
PARTS = [
    ("open", "year", 2 * B, ["OUR FIRST YEAR."], [("613.mov", 0.5, 6 * B)]),
    ("r1", "stat", 8 * B, ["9 SESSIONS"], [("110.mp4", 5.0, 2 * B), ("417.mp4", 1.5, 2 * B)]),
    ("r2", "stat", 12 * B, ["9 VENUES"], [("488.mp4", 10.5, B), ("549.mov", 2.6, B), ("600.mov", 3.5, B)]),
    ("r3", "stat", 15 * B, ["1 WORKSHOP"], [("187.mov", 4.5, B * 3 // 2)]),
    ("r4", "stat", 15 * B + 27, ["1 YOUTH SUMMIT"], [("758.mov", 0.5, B * 3 // 2)]),
    ("r5", "stat", 18 * B, ["ELEVEN", "AFTERNOONS"], [("465.mp4", 0.2, 2 * B)]),
    ("c5", "count", 20 * B, ["5"], [("555.mov", 1.0, B), ("503.mp4", 5.3, B)]),
    ("c4", "count", 22 * B, ["4"], [("562.mov", 6.0, B), ("424.mp4", 11.0, B)]),
    ("c3", "count", 24 * B, ["3"], [("630.mov", 3.0, B), ("761.mov", 1.0, B)]),
    ("c2", "count", 26 * B, ["2"], [("583.mov", 12.5, B), ("429.mp4", 20.0, B)]),
    ("c1", "count", 28 * B, ["1"], [("me034.mov", 21.5, 2 * B)]),
    ("m1", "more", 34 * B, ["MORE SESSIONS."], [("555.mov", 8.0, 2 * B), ("424.mp4", 14.5, 2 * B)]),
    ("m2", "more", 38 * B, ["MORE TEACHING."], [("me030.mov", 0.4, 4 * B)]),
    ("m3", "more", 42 * B, ["MORE COMMUNITY WORK."], [("503.mp4", 6.4, 2 * B), ("761.mov", 2.6, 2 * B)]),
    ("m4", "more", 46 * B, ["WE'LL GROW MORE."], [("758.mov", 6.0, 2 * B), ("600.mov", 20.0, 2 * B)]),
    ("m5", "more", 50 * B, ["WE'LL SHOW UP", "MORE."], [("630.mov", 5.6, 2 * B), ("429.mp4", 24.0, 2 * B)]),
    ("m6", "more", 54 * B, ["WE'LL DO MORE", "FOR OUR COMMUNITY."], [("417.mp4", 4.0, 2 * B), ("488.mp4", 15.3, 2 * B)]),
    ("m7", "more", 58 * B, ["LET'S GO, KARACHI."], [("me034.mov", 27.4, 4 * B)]),
]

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
for pi, (key, kind, f0, lines, clips) in enumerate(PARTS):
    f = f0; ZONE = ZONES.get(kind, ZONE_REST)
    for clip, ss, n in clips:
        i = len(shots); d = os.path.join(M, "s%02d" % i); src = os.path.join(SRC, clip); os.makedirs(d)
        rec = dict(i=i, part=pi, kind=kind, clip=clip, f0=f, n=n); f += n
        w, h = probe(src)
        H = max(1920, int(round(h * 1080 / w / 2)) * 2)                      # height once the clip is 1080 wide
        pre = "fps=30,scale=1080:%d:flags=lanczos" % H
        tops = []                                                            # where are the faces? (five frames across the shot)
        for k in range(5):
            tmp = os.path.join(M, "_p.jpg"); run("-ss", str(ss + k * (n / FPS) / 4.01), "-i", src, "-frames:v", "1", "-vf", pre, "-q:v", "3", tmp)
            im = cv2.imread(tmp); det.setInputSize((540, H // 2)); _, fc = det.detect(cv2.resize(im, (540, H // 2)))
            tops += [a[1] * 2 for a in (fc if fc is not None else []) if a[3] * 2 >= 34]
        os.remove(tmp)
        ymin = float(min(tops)) if tops else 9999
        c0 = max(0, min((H - 1920) // 2, int(ymin - ZONE)))                  # crop window: as centred as the faces allow
        z = 1.0 if ymin - c0 >= ZONE else float(min(1.3, ZONE / max(1.0, ymin - c0)))   # still under the label: push in from the top edge
        W2 = int(round(1080 * z / 2)) * 2; H2 = int(round(1920 * z / 2)) * 2
        sharp = ",unsharp=5:5:0.6:5:5:0.0" if w < 1000 else ",unsharp=5:5:0.3:5:5:0.0"
        vf = pre + ",crop=1080:1920:0:%d,scale=%d:%d:flags=lanczos,crop=1080:1920:%d:0%s,scale=out_color_matrix=bt601:out_range=pc,format=yuvj444p" % (c0, W2, H2, (W2 - 1080) // 2, sharp)
        run("-ss", str(ss), "-i", src, "-frames:v", str(n + 2), "-vf", vf, "-q:v", "1", os.path.join(d, "f%04d.jpg"))
        got = len(os.listdir(d)); clear = int((ymin - c0) * z) if tops else None
        rec.update(src=[w, h], got=got, zoom=round(z, 3), clear=clear); shots.append(rec)
        assert got >= n, "%s is too short for its shot" % clip
        print("%2d %-5s %-10s %4dx%-4d faces from y=%s crop %d zoom %.2f -> clear to %s %s" % (i, key, clip, w, h, int(ymin) if tops else None, c0, z, clear, "" if (clear or 9999) >= ZONE - 2 else "  <-- FACE UNDER LABEL"))
    parts.append(dict(key=key, kind=kind, f0=f0, f1=f, lines=lines))

cut = dict(fps=FPS, beat=B, shots=shots, parts=parts, start=2 * B, count=[20 * B, BOOM], boom=BOOM, anthem=ANTHEM, end=END, frames=TOTAL, dur=TOTAL / FPS)
json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
print("boom %.1fs, anthem %.1fs, end card %.1fs, total %.1fs" % (BOOM / FPS, ANTHEM / FPS, END / FPS, TOTAL / FPS))
