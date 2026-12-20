"""Edit list and footage prep for the collage cut of the "If you're a student in Karachi" reel.

  python3 cut.py <raw dir> <own clips dir> <yunet.onnx>

<raw dir> holds clips from the sessions folder as NNN.mp4/.mov (NNN = index in the folder listing), <own clips dir>
the organiser's own clips the same way. Writes media/<clip>/f0001.jpg... (30 fps, already cropped to its panel)
and media/cut.js. Nothing is generated or retouched: cuts, crops, resizing and sharpening only.

Style: the footage fills the screen, split into panels that change in time with the track (about 89 BPM; half
beats fall on 0.2085 + 0.33675 k). The headline is laid over the top of the screen, so every clip in a panel that
touches the top is cropped (and, if needed, zoomed a little) until no face sits under the type; YuNet finds the faces.
   0.00- 5.60  one panel, a new room every beat           headline: the hook
   5.60-10.65  two stacked panels, taking turns each half beat   headline: BUILD / LAUGH / MEET PEOPLE / LEARN AI
  10.65-12.67  three strips, filled one at a time          headline: FREE. HANDS-ON. EVERY FEW WEEKS.
  12.67-16.04  four tiles, one changes each half beat      headline: COME. BUILD. TOGETHER.
  16.04        end card
"""
import os, sys, glob, json, shutil, subprocess, concurrent.futures as cf

G0, HALF = 0.2085, 0.33675
DUR, END_K = 17.8, 47
STAGE = dict(x=0, y=0, w=1080, h=1920, gap=10)
ZONE = dict(one=600, duo=540, trio=490, quad=335)      # how far down the headline reaches in each layout, px

def g(k): return round(G0 + HALF * k, 3)

# panel boxes inside the stage, per layout
def boxes(layout):
    W, H, G = STAGE["w"], STAGE["h"], STAGE["gap"]
    if layout == "one": return [(0, 0, W, H)]
    if layout == "duo": h = (H - G) // 2; return [(0, 0, W, h), (0, h + G, W, h)]
    if layout == "trio": w = (W - 2 * G) // 3; return [(i * (w + G), 0, w, H) for i in range(3)]
    w, h = (W - G) // 2, (H - G) // 2
    return [(0, 0, w, h), (w + G, 0, w, h), (0, h + G, w, h), (w + G, h + G, w, h)]

# (half beat it appears on, panel, source, start second, focus x 0-1, focus y 0-1)   r = sessions folder, m = own folder
SECTIONS = [
    ("one", 0, 16, [
        (0, 0, "r189", 0.4, .5, .38),     # SZABIST, down the aisle   (k 0 = second 0.00, before the first beat)
        (2, 0, "r141", 2.0, .5, .55),     # Session 5, laptops on the floor
        (4, 0, "r311", 1.0, .5, .5),      # Session 3
        (6, 0, "r108", 1.5, .5, .6),      # Session 2, on the rooftop
        (8, 0, "r409", 33.0, .5, .5),     # Session 4
        (10, 0, "r510", 1.0, .5, .5),     # Karachi Youth Summit, the crowd at the stall
        (12, 0, "r141", 14.0, .5, .5),    # Session 5 again, further into the afternoon
        (14, 0, "r613", 1.0, .5, .5),     # Karachi Youth Summit, around a laptop
    ]),
    ("duo", 16, 31, [                     # the top panel takes the shots whose faces sit low, so the headline stays clear
        (16, 0, "r466", 3.6, .5, .5),     # BUILD: hands on a laptop
        (16, 1, "r318", 0.5, .5, .62),    # Session 3 laptop on the floor
        (17, 1, "r348", 1.0, .5, .42),    # Session 3 around a table
        (18, 0, "r473", 20.0, .5, .45),   # Session 8 demo at the screen
        (19, 1, "r130", 4.0, .5, .5),     # Session 2 at night
        (20, 0, "r198", 1.0, .5, .5),     # LAUGH: the 24th Street meetup
        (21, 1, "r540", 9.0, .5, .42),    # the organiser's selfie video at the Youth Summit
        (22, 0, "r203", 8.0, .5, .4),     # cafe meetup
        (23, 1, "r236", 1.0, .5, .4),     # late-night table
        (24, 0, "r485", 5.0, .5, .32),    # MEET PEOPLE: Youth Summit
        (25, 1, "r505", 2.0, .5, .5),
        (26, 0, "r212", 1.0, .5, .5),     # KU meetup
        (27, 1, "r193", 0.3, .5, .32),    # SZABIST
        (28, 0, "r126", 6.0, .5, .3),     # LEARN AI: Session 2
        (29, 1, "r335", 1.0, .5, .3),     # Session 3
        (30, 0, "r398", 4.0, .5, .46),    # Session 4
    ]),
    ("trio", 31, 37, [
        (31, 0, "r167", 20.0, .5, .5),    # at the ideas wall
        (33, 1, "r466", 1.0, .5, .5),     # hands on a laptop
        (35, 2, "r469", 1.5, .52, .5),    # the organiser on the mic
    ]),
    ("quad", 37, 47, [
        (37, 0, "r144", 2.0, .5, .4),     # Session 5 game
        (37, 1, "r422", 3.0, .5, .5),     # Session 4, gathering for the photo
        (37, 2, "r264", 0.5, .5, .55),    # meetup on the grass
        (37, 3, "r592", 3.0, .5, .45),    # Youth Summit, ideas on sticky notes
        (38, 0, "r607", 3.0, .5, .5),     # Youth Summit crowd
        (39, 3, "r356", 3.0, .5, .3),     # a student on the mic at the ideas wall
        (40, 1, "r175", 0.5, .5, .5),     # SZABIST, the hall
        (41, 2, "r156", 3.0, .5, .4),     # Session 5 game
        (42, 0, "r158", 1.0, .5, .45),    # Session 5
        (43, 3, "r293", 0.5, .5, .5),     # walking out together
        (44, 1, "r123", 0.1, .5, .9),     # Session 2
        (45, 2, "r207", 0.4, .42, .3),    # KU meetup from above: the organiser with a laptop
        (46, 3, "r516", 4.0, .5, .5),     # Youth Summit group photo
    ]),
]
# headline cues: (half beat, kind, text)
TEXT = [
    (0, "hook1", "IF YOU’RE A STUDENT"), (2, "hook2", "IN KARACHI"), (6, "hook3", "you need this kind of baithak"),
    (16, "word", "BUILD"), (20, "word", "LAUGH"), (24, "word", "MEET PEOPLE"), (28, "word", "LEARN AI"),
    (31, "stack", "FREE."), (33, "stack", "HANDS-ON."), (35, "stack2", "EVERY FEW WEEKS."),
    (37, "stack", "COME."), (40, "stack", "BUILD."), (43, "stack2", "TOGETHER."),
]

def main():
    RAW, MINE = sys.argv[1], sys.argv[2]
    HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media")
    clips, secs = [], []
    for layout, k0, k1, evs in SECTIONS:
        bx = boxes(layout); secs.append(dict(layout=layout, t0=0.0 if k0 == 0 else g(k0), t1=g(k1), boxes=bx))
        for i, (k, p, src, start, fx, fy) in enumerate(evs):
            nxt = [e[0] for e in evs[i + 1:] if e[1] == p]
            t0 = 0.0 if k == 0 else g(k); t1 = g(nxt[0]) if nxt else g(k1)
            clips.append(dict(id=len(clips), sec=len(secs) - 1, panel=p, src=src, start=start, fx=fx, fy=fy, t0=t0, t1=t1, w=bx[p][2], h=bx[p][3]))
    import cv2
    tmp = os.path.join(M, "probe"); os.makedirs(tmp, exist_ok=True)
    def faces(c, f, span):
        """Faces in a few frames of the part of the clip that is used, as fractions of the source frame."""
        det = cv2.FaceDetectorYN_create(sys.argv[3], "", (320, 320), 0.6); out = []; size = None
        for j in range(4):
            g_ = os.path.join(tmp, "%02d_%d.jpg" % (c["id"], j))
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "%.2f" % (c["start"] + span * j / 3), "-i", f, "-vf", "scale=540:-2", "-frames:v", "1", g_])
            im = cv2.imread(g_)
            if im is None: continue
            size = (im.shape[1], im.shape[0]); det.setInputSize(size)
            _, fs = det.detect(im)
            for r in (fs if fs is not None else []): out.append((r[0] / size[0], r[1] / size[1], r[2] / size[0], r[3] / size[1]))
        return size, out
    def prep(c):
        d = os.path.join(M, "%02d" % c["id"]); n = int(round((c["t1"] - c["t0"] + 0.45) * 30)) + 2      # a little extra for the slide to the next clip
        f = glob.glob(os.path.join(MINE if c["src"][0] == "m" else RAW, c["src"][1:] + ".*"))[0]
        w, h = c["w"], c["h"]; layout = secs[c["sec"]]["layout"]; top = secs[c["sec"]]["boxes"][c["panel"]][1] == 0
        size, fs = faces(c, f, c["t1"] - c["t0"])
        W0, H0 = size; cover = max(w / W0, h / H0); zoom, note = 1.0, ""
        sw, sh = W0 * cover, H0 * cover; x0, y0 = (sw - w) * c["fx"], (sh - h) * c["fy"]
        if top:
            zone = ZONE[layout]
            for z in [1 + 0.05 * i for i in range(9)]:
                s = cover * z; sw, sh = W0 * s, H0 * s; x0 = (sw - w) * c["fx"]
                seen = [(fy_ * sh, (fy_ + fh) * sh) for fx_, fy_, fw, fh in fs if fw * sw >= 34 and x0 - 20 <= (fx_ + fw / 2) * sw <= x0 + w + 20]
                if not seen: y0 = (sh - h) * c["fy"]; zoom = z; break
                lo, hi = max(0, max(b for a, b in seen) - h + 12), min(min(a for a, b in seen) - zone, sh - h)
                zoom = z
                if lo <= hi: y0 = lo + 0.7 * (hi - lo); break
                y0 = min(max(0, min(a for a, b in seen) - zone), sh - h); note = "FACE UNDER TEXT"
            else: pass
            if note and lo <= hi: note = ""
        sw, sh = int(round(W0 * cover * zoom / 2)) * 2, int(round(H0 * cover * zoom / 2)) * 2
        x0, y0 = int(min(max(0, x0), sw - w)), int(min(max(0, y0), sh - h))
        c["zoom"] = round(zoom, 2); c["note"] = note
        tag = d + "/.%s_%.2f_%dx%d_%d_%d_%d_%d" % (c["src"], c["start"], w, h, sw, sh, x0, y0)
        if len(glob.glob(d + "/*.jpg")) < min(n, 8) or not os.path.exists(tag):
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            vf = "fps=30,scale=%d:%d:flags=lanczos,crop=%d:%d:%d:%d,unsharp=5:5:0.45" % (sw, sh, w, h, x0, y0)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(c["start"]), "-i", f, "-vf", vf, "-frames:v", str(n), "-q:v", "1", d + "/f%04d.jpg"], check=True)
            open(tag, "w").close()
        c["n"] = len(glob.glob(d + "/*.jpg"))
        return c
    for d in glob.glob(M + "/[0-9][0-9]"):
        if int(os.path.basename(d)) >= len(clips): shutil.rmtree(d)
    with cf.ThreadPoolExecutor(6) as ex: clips = list(ex.map(prep, clips))
    shutil.rmtree(tmp, ignore_errors=True)
    cut = dict(dur=DUR, endAt=g(END_K), lastHit=16.74, stage=STAGE, secs=secs, clips=clips, text=[[0.1 if k == 0 else g(k), kind, s] for k, kind, s in TEXT])
    os.makedirs(M, exist_ok=True)
    open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
    json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
    for c in clips: print("%2d %5.2f-%5.2f %-5s p%d %-5s %4dx%-4d n=%-3d zoom %.2f %s" % (c["id"], c["t0"], c["t1"], secs[c["sec"]]["layout"], c["panel"], c["src"], c["w"], c["h"], c["n"], c["zoom"], c["note"]))

if __name__ == "__main__": main()
