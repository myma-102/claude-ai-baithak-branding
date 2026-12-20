"""Edit list and footage prep for the collage cut of the "If you're a student in Karachi" reel.

  python3 cut.py <raw dir> <own clips dir>

<raw dir> holds clips from the sessions folder as NNN.mp4/.mov (NNN = index in the folder listing), <own clips dir>
the organiser's own clips the same way. Writes media/<clip>/f0001.jpg... (30 fps, already cropped to its panel)
and media/cut.js. Nothing is generated or retouched: cuts, crops, resizing and sharpening only.

Style: the footage sits in a framed stage under the headline, so type never covers a face. The stage is split
into panels and the panels change in time with the track (about 89 BPM; half beats fall on 0.2085 + 0.33675 k):
   0.00- 5.60  one panel, a new room every beat           headline: the hook
   5.60-10.65  two stacked panels, taking turns each half beat   headline: BUILD / LAUGH / MEET PEOPLE / LEARN AI
  10.65-12.67  three strips, filled one at a time          headline: FREE. HANDS-ON. EVERY FEW WEEKS.
  12.67-16.04  four tiles, one changes each half beat      headline: COME. BUILD. TOGETHER.
  16.04        end card
"""
import os, sys, glob, json, shutil, subprocess, concurrent.futures as cf

G0, HALF = 0.2085, 0.33675
DUR, END_K = 17.8, 47
STAGE = dict(x=40, y=590, w=1000, h=1050, gap=12)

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
        (12, 0, "r368", 15.0, .5, .5),    # Session 4, the whole room
        (14, 0, "r613", 1.0, .5, .5),     # Karachi Youth Summit, around a laptop
    ]),
    ("duo", 16, 31, [
        (16, 0, "r378", 13.0, .5, .5),    # BUILD: Session 4 laptops
        (16, 1, "r318", 0.5, .5, .62),    # Session 3 laptop on the floor
        (17, 1, "r130", 4.0, .5, .5),     # Session 2 at night
        (18, 0, "r348", 1.0, .5, .42),    # Session 3 around a table
        (19, 1, "r473", 20.0, .5, .45),   # Session 8 demo at the screen
        (20, 0, "r198", 1.0, .5, .5),     # LAUGH: the 24th Street meetup
        (21, 1, "r540", 9.0, .5, .42),    # the organiser's selfie video at the Youth Summit
        (22, 0, "r203", 8.0, .5, .4),     # cafe meetup
        (23, 1, "r236", 1.0, .5, .4),     # late-night table
        (24, 0, "r485", 5.0, .5, .32),    # MEET PEOPLE: Youth Summit
        (25, 1, "r505", 2.0, .5, .5),
        (26, 0, "r193", 0.3, .5, .32),    # SZABIST
        (27, 1, "r212", 1.0, .5, .5),     # KU meetup
        (28, 0, "r126", 6.0, .5, .3),     # LEARN AI: Session 2
        (29, 1, "r335", 1.0, .5, .3),     # Session 3
        (30, 0, "r398", 4.0, .5, .46),    # Session 4
    ]),
    ("trio", 31, 37, [
        (31, 0, "r356", 3.0, .5, .5),     # a student at the ideas wall
        (33, 1, "r466", 1.0, .5, .5),     # hands on a laptop
        (35, 2, "r469", 1.5, .52, .5),    # the organiser on the mic
    ]),
    ("quad", 37, 47, [
        (37, 0, "r144", 2.0, .5, .4),     # Session 5 game
        (37, 1, "r422", 3.0, .5, .5),     # Session 4, gathering for the photo
        (37, 2, "r264", 0.5, .5, .55),    # meetup on the grass
        (37, 3, "r592", 3.0, .5, .45),    # Youth Summit, ideas on sticky notes
        (38, 0, "r156", 3.0, .5, .4),
        (39, 3, "r167", 20.0, .5, .4),    # at the ideas wall
        (40, 1, "r293", 0.5, .5, .5),     # walking out together
        (41, 2, "r607", 3.0, .5, .5),     # Youth Summit crowd
        (42, 0, "r259", 0.5, .5, .45),    # cafe meetup
        (43, 3, "r158", 1.0, .5, .45),    # Session 5
        (44, 1, "r207", 0.4, .42, .3),    # KU meetup from above: the organiser with a laptop
        (45, 2, "r123", 0.1, .5, .9),     # Session 2
        (46, 0, "r516", 4.0, .5, .5),     # Youth Summit group photo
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
    def prep(c):
        d = os.path.join(M, "%02d" % c["id"]); n = int(round((c["t1"] - c["t0"] + 0.45) * 30)) + 2      # a little extra for the slide to the next clip
        tag = d + "/.%s_%.2f_%dx%d_%.2f_%.2f" % (c["src"], c["start"], c["w"], c["h"], c["fx"], c["fy"])
        if len(glob.glob(d + "/*.jpg")) < min(n, 8) or not os.path.exists(tag):
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            f = glob.glob(os.path.join(MINE if c["src"][0] == "m" else RAW, c["src"][1:] + ".*"))[0]
            w, h = c["w"], c["h"]
            vf = "fps=30,scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d:(iw-%d)*%.3f:(ih-%d)*%.3f,unsharp=5:5:0.45" % (w, h, w, h, w, c["fx"], h, c["fy"])
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(c["start"]), "-i", f, "-vf", vf, "-frames:v", str(n), "-q:v", "1", d + "/f%04d.jpg"], check=True)
            open(tag, "w").close()
        c["n"] = len(glob.glob(d + "/*.jpg"))
        return c
    for d in glob.glob(M + "/[0-9][0-9]"):
        if int(os.path.basename(d)) >= len(clips): shutil.rmtree(d)
    with cf.ThreadPoolExecutor(6) as ex: clips = list(ex.map(prep, clips))
    cut = dict(dur=DUR, endAt=g(END_K), lastHit=16.74, stage=STAGE, secs=secs, clips=clips, text=[[0.1 if k == 0 else g(k), kind, s] for k, kind, s in TEXT])
    os.makedirs(M, exist_ok=True)
    open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
    json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
    for c in clips: print("%2d %5.2f-%5.2f %-5s p%d %-5s %4dx%-4d n=%d" % (c["id"], c["t0"], c["t1"], secs[c["sec"]]["layout"], c["panel"], c["src"], c["w"], c["h"], c["n"]))

if __name__ == "__main__": main()
