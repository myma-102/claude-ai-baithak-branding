"""New Year reel, the energetic one: 2026 in fast cuts, the year rolls over on the drop, then 2027.

  python3 cut.py <footage dir> <yunet.onnx>

<footage dir> holds the clips named in PARTS (from the Drive folders of the sessions; the two me*.mov clips are the
organiser's own). The figures are the ones on ai-baithak.com: nine sessions, nine venues, one workshop (SZABIST),
one youth summit (Expo Center), eleven afternoons, all free. The end card only says that Session 10 is coming in
January: no date, venue, time or topic, as the organiser asked.

Cut to the music (120 BPM, a beat every 15 frames): 14 s of 2026 in full colour with the figures on stickers, a
two-second lift on an orange card where 2026 rolls over to 2027 exactly on the drop, "Hello 2027", ten seconds of
what the community will do more of, and the end card. Stickers sit in the top of the frame; every shot is cropped
(and pushed in if needed) so no face is under them.

Writes media/sNN/fNNNN.jpg (each shot as 1080x1920 frames), media/cut.js and media/cut.json.
"""
import os, sys, json, subprocess, shutil, cv2
SRC, YUNET = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media"); FPS = 30; B = 15   # frames in a beat
ZONE = 560            # stickers live above this line (px from the top of the 1920 frame)
ROLL, DROP, LINES, END, HIT, TOTAL = 28 * B, 32 * B, 36 * B, 56 * B, 953, 975   # 14 s, 16 s, 18 s, 28 s, the last hit (31.75 s), 32.5 s

# part, first beat, small sticker, large sticker lines (text, largest type size), [clip, start second, beats] ...
PARTS = [
    ("a1", 0, None, [("2026", 170), ("WHAT A YEAR.", 84)], [("613.mov", 1.0, 1), ("417.mp4", 2.5, 1), ("555.mov", 12.0, 1), ("600.mov", 5.0, 1)]),
    ("a2", 4, "IN 2026", [("9 SESSIONS", 170)], [("110.mp4", 5.0, 2), ("424.mp4", 11.5, 2)]),
    ("a3", 8, "IN 2026", [("9 VENUES", 170)], [("549.mov", 2.6, 2), ("613.mov", 9.0, 2)]),
    ("a4", 12, "IN 2026", [("1 WORKSHOP", 170)], [("187.mov", 4.5, 2)]),
    ("a5", 14, "IN 2026", [("1 YOUTH SUMMIT", 170)], [("758.mov", 0.5, 2)]),
    ("a6", 16, "IN 2026", [("ELEVEN AFTERNOONS", 170)], [("488.mp4", 15.3, 2), ("562.mov", 6.0, 2)]),
    ("a7", 20, "IN 2026", [("ALWAYS FREE.", 170)], [("600.mov", 20.0, 2), ("630.mov", 3.0, 2)]),
    ("a8", 24, None, [("AND THAT WAS", 110), ("JUST YEAR ONE.", 110)], [("429.mp4", 20.0, 2), ("465.mp4", 0.2, 2)]),
    ("b1", 36, "IN 2027", [("MORE SESSIONS.", 170)], [("555.mov", 8.0, 2), ("417.mp4", 4.0, 2)]),
    ("b2", 40, "IN 2027", [("MORE TEACHING.", 170)], [("me030.mov", 0.4, 4)]),
    ("b3", 44, "IN 2027", [("MORE COMMUNITY WORK.", 170)], [("503.mp4", 6.4, 2), ("761.mov", 2.6, 2)]),
    ("b4", 48, "IN 2027", [("WE'LL GROW MORE.", 170)], [("758.mov", 6.0, 2)]),
    ("b5", 50, "IN 2027", [("SHOW UP MORE.", 170)], [("429.mp4", 24.0, 2)]),
    ("b6", 52, "IN 2027", [("DO MORE FOR", 110), ("OUR COMMUNITY.", 110)], [("630.mov", 5.6, 2), ("me034.mov", 27.6, 2)]),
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
for pi, (key, b0, kicker, lines, clips) in enumerate(PARTS):
    f = f0 = b0 * B
    for clip, ss, beats in clips:
        n = beats * B; i = len(shots); d = os.path.join(M, "s%02d" % i); src = os.path.join(SRC, clip); os.makedirs(d)
        rec = dict(i=i, part=pi, clip=clip, f0=f, n=n); f += n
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
        z = 1.0 if ymin - c0 >= ZONE else float(min(1.3, ZONE / max(1.0, ymin - c0)))   # still under the sticker: push in from the top edge
        W2 = int(round(1080 * z / 2)) * 2; H2 = int(round(1920 * z / 2)) * 2
        sharp = ",unsharp=5:5:0.6:5:5:0.0" if w < 1000 else ",unsharp=5:5:0.3:5:5:0.0"
        vf = pre + ",crop=1080:1920:0:%d,scale=%d:%d:flags=lanczos,crop=1080:1920:%d:0%s,scale=out_color_matrix=bt601:out_range=pc,format=yuvj444p" % (c0, W2, H2, (W2 - 1080) // 2, sharp)
        run("-ss", str(ss), "-i", src, "-frames:v", str(n + 2), "-vf", vf, "-q:v", "1", os.path.join(d, "f%04d.jpg"))
        got = len(os.listdir(d)); clear = int((ymin - c0) * z) if tops else None
        rec.update(src=[w, h], got=got, zoom=round(z, 3), clear=clear); shots.append(rec)
        assert got >= n, "%s is too short for its shot" % clip
        print("%2d %-3s %-10s %4dx%-4d faces from y=%s crop %d zoom %.2f -> clear to %s %s" % (i, key, clip, w, h, int(ymin) if tops else None, c0, z, clear, "" if (clear or 9999) >= ZONE - 2 else "  <-- FACE UNDER STICKER"))
    parts.append(dict(key=key, era=0 if key[0] == "a" else 1, f0=f0, f1=f, kicker=kicker, lines=lines))
assert parts[7]["f1"] == ROLL and parts[-1]["f1"] == END
cut = dict(fps=FPS, beat=B, shots=shots, parts=parts, roll=ROLL, drop=DROP, lines=LINES, end=END, hit=HIT, frames=TOTAL, dur=TOTAL / FPS)
json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
print("year rolls %.1fs, drop %.1fs, lines %.1fs, end card %.1fs, total %.1fs" % (ROLL / FPS, DROP / FPS, LINES / FPS, END / FPS, TOTAL / FPS))
