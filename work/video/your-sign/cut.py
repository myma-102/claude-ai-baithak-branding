"""Edit list for the "50 strangers, 3 hours" reel and footage prep.

  python3 cut.py <raw dir> <interviews dir>

<raw dir> holds the clips picked from the sessions folder as NNN.mp4/.mov (NNN = index in the folder listing),
<interviews dir> holds the Session 8 reaction clips as NN.mp4. Session 8 phone clips come from ../s8-building/media.
Writes media/<shot>/f0001.jpg... (30 fps) and media/cut.js. Nothing is generated or retouched: cuts, crops,
rotation, resizing, noise clean-up and sharpening only.

Each clip is treated by how much it has to be enlarged and how heavily it was compressed (see `chain`): clips
that arrive small or as low-bitrate copies are deblocked and denoised before scaling and sharpened harder after;
full-size clips only get a light sharpen so they survive the platforms' recompression.

The reel is cut to a reference track at 120 BPM whose beats fall on 0.44 + 0.5 n seconds:
  0.00- 8.44  sung intro, no drums      -> hook text over four crowds
  8.44-19.94  drop 1 (23 beats)         -> cuts on the beat
 19.94-25.94  music ducked              -> two attendee reactions (their own voices)
 25.94-30.44  drop 2 (9 beats)
 30.44-33.94  music ducked              -> one reaction, one pick-up shot
 33.94-40.94  drop 3 (14 beats)         -> ends on group photos
 41.63        final hit                 -> end card
"""
import os, sys, glob, json, shutil, subprocess, concurrent.futures as cf

B0, BEAT = 0.44, 0.5
DUR = 44.6
HOOK = ["50 STRANGERS,<br>3 HOURS", "This is your sign to stop spending your weekend at home and learn AI in fun", "with AI Baithak"]

# (length, source, start second in the source, mode, options)   length: beats inside a drop, seconds elsewhere
INTRO = [  # absolute end times
    (2.44, "r185", 6.0, "full", {}),            # SZABIST hall
    (4.44, "r343", 6.0, "full", {}),            # Session 3, everyone gathering (intro shots are picked so no face sits under the hook)
    (6.44, "s8:crowd6", 0.0, "full", {}),       # Session 8
    (8.44, "r305", 6.0, "full", {}),            # Session 3 circle
]
DROP1 = [
    (2, "r071", 0.0, "card", {}),               # Session 2 hands-in huddle
    (1, "s8:group1", 0.5, "full", {}),          # Session 8, hands up
    (1, "r418", 6.0, "full", {}),               # Session 4 activity
    (2, "r901", 0.3, "full", {}),               # KU meetup: the organiser walking someone through it on a laptop (901 = clip from his own folder)
    (1, "r282", 5.0, "card", {}),               # meetup: bumper cars
    (1, "s8:help1", 0.4, "full", {}),
    (2, "r075", 3.6, "full", {"rot": 2}),       # Session 2, working it out together
    (1, "r125", 0.4, "full", {}),               # Session 2, two on one laptop
    (1, "s8:demo3", 0.6, "full", {}),
    (2, "s8:host1", 0.4, "full", {}),           # the organiser on the mic
    (1, "r331", 3.0, "full", {}),               # Session 3 crowd
    (1, "r142", 6.0, "full", {}),               # Session 5 circle game
    (2, "r379", 0.3, "full", {}),               # the AI Baithak cake
    (1, "r419", 7.0, "card", {}),               # cutting it
    (1, "s8:laptop1", 0.5, "full", {}),
    (2, "r404", 14.0, "full", {}),              # Session 4, everyone on the floor
    (1, "r345", 0.6, "full", {}),               # Session 3 handshake
]
BRIDGE1 = [  # (seconds, source, start, mode, options with subtitles in source time)
    (3.55, "iv03", 37.25, "full", {"caps": [(37.33, 40.72, "Humne *activities* ki, *group work* kiya, *networking* ki.")], "voice": (37.25, 40.80)}),
    (2.45, "iv00", 31.85, "full", {"caps": [(31.90, 34.28, "Overall session was *so good*, so amazing.")], "voice": (31.85, 34.30)}),
]
DROP2 = [
    (2, "r291", 0.4, "card", {}),               # meetup group selfie
    (1, "s8:demo6", 0.5, "full", {}),
    (1, "s8:demo8", 0.5, "full", {}),
    (2, "r332", 13.0, "full", {}),              # Session 3 crowd
    (1, "r377", 0.6, "full", {}),               # Session 4 laptops
    (2, "s8:group2", 0.5, "full", {}),          # Session 8 circle game
]
BRIDGE2 = [
    (3.0, "iv00", 3.05, "full", {"caps": [(3.48, 4.68, "Bohat *acha* laga,"), (4.70, 5.52, "bohat *maza* aaya!")], "voice": (3.40, 5.55)}),
    (0.5, "s8:help3", 0.6, "full", {}),
]
DROP3 = [
    (2, "s8:demo4", 0.4, "full", {}),
    (1, "s8:talk1", 0.5, "full", {}),           # the speaker
    (1, "r366", 9.0, "full", {}),               # Session 4 registration desk
    (2, "r355", 3.0, "full", {}),               # Session 3, ideas wall
    (1, "r177", 5.0, "full", {}),               # SZABIST crowd
    (1, "s8:crowd4", 0.4, "full", {}),
    (2, "r415", 1.6, "full", {}),               # Session 4, the room laughing
    (2, "r107", 2.0, "full", {"rot": 2}),       # Session 2 group photo
    (2, "r423", 5.0, "pan", {"hold": 0.75}),    # Session 4 group photo, panned and held into the final hit
]
END_AT = 41.63

def timeline():
    shots, t = [], 0.0
    for end, *rest in INTRO: shots.append([t, end, *rest, "intro"]); t = end
    for sec, lst, beats in (("drop", DROP1, True), ("talk", BRIDGE1, False), ("drop", DROP2, True), ("talk", BRIDGE2, False), ("drop", DROP3, True)):
        for i, (ln, *rest) in enumerate(lst):
            d = ln * BEAT if beats else ln
            shots.append([t, t + d, *rest, sec + ("0" if i == 0 else "")]); t = round(t + d, 3)
    return shots

def main():
    RAW, IV = sys.argv[1], sys.argv[2]
    HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media"); S8 = os.path.join(HERE, "..", "s8-building", "media", "v")
    shots = timeline(); out = []; fx = ["punch", "whipL", "tilt", "whipR"]
    def chain(f, mode, o):
        """Filters before and after scaling, chosen from the clip's size and bitrate."""
        p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,bit_rate:stream_side_data=rotation", "-of", "json", f], capture_output=True, text=True).stdout)["streams"][0]
        w, h = p["width"], p["height"]; rot = 0
        for sd in p.get("side_data_list", []): rot = sd.get("rotation", rot)
        if abs(int(rot)) in (90, 270) or "rot" in o: w, h = h, w
        up = {"full": max(1080 / w, 1920 / h), "card": 972 / min(w, h * 4 / 3), "pan": 1920 / h}[mode]
        if int(p.get("bit_rate", 0)) < 3_000_000: return ["deblock=filter=weak:block=8", "hqdn3d=2:2:5:5"], ["unsharp=7:7:0.9:5:5:0.0", "cas=0.4"]
        if up > 1.2: return ["hqdn3d=1:1:3:3"], ["unsharp=5:5:0.7", "cas=0.45"]
        return [], ["unsharp=5:5:0.5", "cas=0.25"]
    def prep(a):
        i, (t0, t1, src, start, mode, o, sec) = a
        d = os.path.join(M, "%02d" % i); n = int(round((t1 - t0 + o.get("hold", 0)) * 30)) + 2
        tag = d + "/.hq_%s_%.2f_%s%s" % (src.replace(":", "_"), start, mode, "_top" if o.get("top") else "")
        if len(glob.glob(d + "/*.jpg")) != n or not os.path.exists(tag):
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            if src.startswith("s8:"):
                f0 = int(round(start * 30))
                for k in range(n): shutil.copy(os.path.join(S8, src[3:], "f%04d.jpg" % (f0 + k + 1)), os.path.join(d, "f%04d.jpg" % (k + 1)))
            else:
                f = glob.glob(os.path.join(IV, src[2:] + ".*"))[0] if src.startswith("iv") else glob.glob(os.path.join(RAW, src[1:] + ".*"))[0]
                pre, post = chain(f, mode, o); fl = "flags=lanczos+accurate_rnd+full_chroma_int"
                vf = (["transpose=%d" % o["rot"]] if "rot" in o else []) + ["fps=30"] + pre
                vf += {"full": ["scale=1080:1920:force_original_aspect_ratio=increase:" + fl, "crop=1080:1920:(iw-1080)/2:0" if o.get("top") else "crop=1080:1920"],
                       "card": ["crop='min(iw,ih*4/3)':ih", "scale=972:-2:" + fl],                   # landscape clips become 4:3 photo cards
                       "pan": ["scale=-2:1920:" + fl]}[mode] + post
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-i", f, "-vf", ",".join(vf), "-frames:v", str(n), "-q:v", "1", d + "/f%04d.jpg"], check=True)
            open(tag, "w").close()
        n = len(glob.glob(d + "/*.jpg"))
        s = dict(i=i, t0=round(t0, 3), t1=round(t1, 3), n=n, mode=mode, sec=sec, src=src, fx=fx[i % 4])
        if "caps" in o: s["caps"] = [[round(t0 + a - start, 2), round(t0 + b - start, 2), txt] for a, b, txt in o["caps"]]
        if "voice" in o: s["voice"] = [src, o["voice"][0], o["voice"][1], round(t0 + o["voice"][0] - start, 3)]
        return s
    with cf.ThreadPoolExecutor(6) as ex: out = list(ex.map(prep, enumerate(shots)))
    cut = dict(dur=DUR, endAt=END_AT, hook=HOOK, shots=out, b0=B0, beat=BEAT)
    open(os.path.join(M, "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
    json.dump(cut, open(os.path.join(M, "cut.json"), "w"))
    for s in out: print("%5.2f-%5.2f %-12s %-5s %3d %s" % (s["t0"], s["t1"], s["src"], s["mode"], s["n"], s["sec"]))

if __name__ == "__main__": main()
