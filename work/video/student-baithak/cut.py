"""Edit list for the "If you're a student in Karachi" reel and footage prep.

  python3 cut.py <raw dir> <own clips dir>

<raw dir> holds the clips picked from the sessions folder as NNN.mp4/.mov (NNN = index in the folder listing),
<own clips dir> holds the organiser's own clips the same way. Session 8 phone clips come from ../s8-building/media.
Writes media/<shot>/f0001.jpg... (30 fps) and media/cut.js. Nothing is generated or retouched: cuts, crops,
rotation, resizing and sharpening only.

The reel is cut to a 17 second reference track at about 89 BPM. Its half beats fall on 0.2085 + 0.33675 k seconds
and every cut sits on one of them:
   0.00- 5.60  hook text over wide rooms (one cut per beat, so the text can be read; shots picked so no face sits under it)
   5.60-10.65  fast run, cuts on beats and half beats
  10.65-12.67  the track thins out          -> three wider shots under one line of text
  12.67-16.04  fast run into the group photos
  16.04        a strong hit                 -> end card (the music stops at 16.9)
"""
import os, sys, glob, json, shutil, subprocess, concurrent.futures as cf

G0, HALF = 0.2085, 0.33675
DUR, END_K = 17.8, 47
HOOK = ["IF YOU’RE A STUDENT<br>IN <i>KARACHI</i>", "you need this kind of baithak"]
MID = "FREE. HANDS-ON.<br>EVERY FEW WEEKS."

# (half beats, source, start second in the source, mode, options, section)
# r = sessions folder, m = the organiser's own folder, s8: = Session 8 phone clips
SEQ = [
    (0, "r185", 2.0, "full", {}, "hook"),            # SZABIST hall (runs from 0.00 to the first beat)
    (2, "r147", 3.0, "full", {}, "hook"),            # Session 5, the room from the back
    (2, "s8:crowd6", 0.3, "full", {}, "hook"),       # Session 8
    (2, "r305", 2.0, "full", {}, "hook"),            # Session 3 circle
    (2, "s8:net1", 0.5, "full", {}, "hook"),         # Session 8, people meeting each other
    (2, "r404", 6.0, "full", {}, "hook"),            # Session 4, everyone on the floor
    (2, "r343", 3.0, "full", {}, "hook"),            # Session 3, everyone gathering
    (2, "r177", 1.0, "full", {}, "hook"),            # SZABIST crowd
    (2, "m030", 1.2, "full", {}, "run0"),            # the organiser on the mic
    (1, "r125", 0.6, "full", {}, "run"),             # two on one laptop
    (1, "s8:laptop1", 0.8, "full", {}, "run"),
    (2, "r071", 0.2, "card", {}, "run"),             # hands-in huddle
    (1, "r418", 2.0, "full", {}, "run"),             # Session 4 activity
    (1, "r287", 1.2, "full", {}, "run"),             # meetup: bumper cars
    (2, "r075", 1.2, "full", {"rot": 2}, "run"),     # working it out together
    (1, "s8:group1", 0.8, "full", {}, "run"),        # hands up
    (1, "r345", 1.0, "full", {}, "run"),             # handshake
    (2, "r291", 2.0, "card", {}, "run"),             # meetup group selfie, taken by the organiser
    (1, "s8:demo3", 0.3, "full", {}, "run"),
    (2, "r331", 2.0, "full", {}, "calm"),            # Session 3 crowd
    (2, "r176", 4.0, "full", {}, "calm"),            # SZABIST, the hall
    (2, "m034", 20.0, "full", {}, "calm"),           # Session 8 circle game
    (2, "m001", 0.6, "full", {}, "run0"),            # KU meetup: the organiser walking someone through it on a laptop
    (1, "r379", 0.5, "full", {}, "run"),             # the AI Baithak cake
    (1, "r225", 0.4, "full", {}, "run"),             # cutting it
    (1, "s8:help1", 0.7, "full", {}, "run"),
    (1, "r142", 2.0, "full", {}, "run"),             # Session 5 circle game
    (2, "r107", 2.4, "full", {"rot": 2}, "run"),     # Session 2 group photo
    (2, "r423", 5.4, "pan", {"hold": 0.5}, "run"),   # Session 4 group photo, panned into the end card
]

def g(k): return round(G0 + HALF * k, 3)

def timeline():
    shots, k = [], 2
    for i, (h, *rest) in enumerate(SEQ):
        if i == 0: shots.append([0.0, g(2), *rest]); continue
        shots.append([g(k), g(k + h), *rest]); k += h
    assert k == END_K, k
    return shots

def main():
    RAW, MINE = sys.argv[1], sys.argv[2]
    HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media"); S8 = os.path.join(HERE, "..", "s8-building", "media", "v")
    shots = timeline(); fx = ["punch", "whipL", "tilt", "whipR"]
    def prep(a):
        i, (t0, t1, src, start, mode, o, sec) = a
        d = os.path.join(M, "%02d" % i); n = int(round((t1 - t0 + o.get("hold", 0)) * 30)) + 2
        tag = d + "/.%s_%.2f_%s" % (src.replace(":", "_"), start, mode)
        if len(glob.glob(d + "/*.jpg")) != n or not os.path.exists(tag):
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            if src.startswith("s8:"):
                f0 = int(round(start * 30))
                for k in range(n): shutil.copy(os.path.join(S8, src[3:], "f%04d.jpg" % (f0 + k + 1)), os.path.join(d, "f%04d.jpg" % (k + 1)))
            else:
                f = glob.glob(os.path.join(MINE if src[0] == "m" else RAW, src[1:] + ".*"))[0]
                vf = (["transpose=%d" % o["rot"]] if "rot" in o else []) + ["fps=30"]
                vf += {"full": ["scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos", "crop=1080:1920"],
                       "card": ["crop='min(iw,ih*4/3)':ih", "scale=972:-2:flags=lanczos"],          # landscape clips become 4:3 photo cards
                       "pan": ["scale=-2:1920:flags=lanczos"]}[mode] + ["unsharp=5:5:0.5"]
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-i", f, "-vf", ",".join(vf), "-frames:v", str(n), "-q:v", "1", d + "/f%04d.jpg"], check=True)
            open(tag, "w").close()
        return dict(i=i, t0=round(t0, 3), t1=round(t1, 3), n=len(glob.glob(d + "/*.jpg")), mode=mode, sec=sec, src=src, fx=fx[i % 4])
    for d in glob.glob(M + "/[0-9][0-9]"):
        if int(os.path.basename(d)) >= len(shots): shutil.rmtree(d)
    with cf.ThreadPoolExecutor(6) as ex: out = list(ex.map(prep, enumerate(shots)))
    cut = dict(dur=DUR, endAt=g(END_K), hook=HOOK, mid=MID, hookOut=g(16), midIn=g(31), midOut=g(37), lastHit=16.74, shots=out)
    open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
    json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
    for s in out: print("%5.2f-%5.2f %-12s %-5s %3d %s" % (s["t0"], s["t1"], s["src"], s["mode"], s["n"], s["sec"]))

if __name__ == "__main__": main()
