"""Edit list for the re-cut of the venue-partnership reel.

  python3 cut.py <original reel .mp4> [strangers|loop127]

The original reel (phone lock-screen hook, six sessions with their titles, "host our next session" end card) is
the only footage source: its frames are extracted to media/fr/ and re-timed here to a different track, with its
own transition frames (blurs, colour flashes) left out and new transitions added in reel.html.

Two soundtracks are supported; both edits use the same 23 shots in the same order, counted in beats.
  strangers  the 120 BPM track from the "50 strangers" reel, shortened (see audio.py). Beat 0.5 s.
             hook 12 beats | Beyond ChatGPT 7, LinkedIn 8, AI agent 8 (the first drop) | KYS stall 9 (second drop)
             | first app 7 (the track thins) | Build with Claude 11 (last drop) | end card
  loop127    the 9.5 s sound from the Instagram reel the organiser sent, about 127 BPM, its 16-beat phrase looped.
             Beat 0.4716 s, first beat 0.115 s in. The soundtrack starts on beat 4 of the phrase, so the phrase
             restarts on timeline beats 12, 28, 44 and 60, each of which is a cut:
             hook 12 | Beyond ChatGPT 7, LinkedIn 9 | AI agent 8 | KYS stall 8 | first app 8 | Build with Claude 12 | end card 12
Every cut is on a beat or, for the shortest shots, a half beat.
"""
import os, sys, json, subprocess, glob

# how each shot arrives, how the one before it leaves, and a note. Same for both tracks.
#   zoom = pulls back from a blurred close-up, whip* = slides in with motion blur, spin, punch, tilt, dip (through black), mix (dissolve), push
STYLE = [
    ("none", "", "phone hook"),
    ("zoom", "zoom", "Beyond ChatGPT, Karachi University: the hall"), ("whipL", "whipL", "the group photo"),
    ("spin", "spin", "LinkedIn Optimization, SZABIST"), ("punch", "", ""), ("whipR", "whipR", ""),
    ("dip", "dip", "Build your first AI agent, Colabs"), ("punch", "", ""), ("whipU", "whipU", ""), ("tilt", "", ""), ("punch", "", ""),
    ("zoom", "", "KYS stall, Expo Center"), ("whipL", "whipL", ""), ("punch", "", ""), ("tilt", "", ""), ("punch", "", ""),
    ("mix", "", "Build your first app with AI, Kitab Ghar"), ("push", "", ""), ("mix", "", ""),
    ("zoom", "zoom", "Build with Claude, Colabs"), ("whipR", "whipR", ""), ("punch", "", ""), ("spin", "spin", ""), ("whipU", "whipU", ""),
    ("zoom", "zoom", "end card"),
]
FLASH = {1: .75, 3: .55, 7: .3, 11: .8, 19: .8, 24: .85}      # white flash on these shots' first frames
HOLD = {0: 148, 24: 1332}                                      # last usable frame of the hook and of the end card
TRACKS = {
    "strangers": dict(
        beat=0.5, lead=0.0, end=72.32, pulses=[66.38],
        # (beat the shot starts on, its first frame in the original, 0-based)
        shots=[(0, 0), (12, 161), (17, 251), (19, 293), (23, 353), (25, 389), (27, 470), (28, 485), (30, 537), (33, 583), (34.5, 626),
               (35, 662), (38, 707), (40, 746), (42, 792), (43.5, 817), (44, 853), (47, 902), (49, 936),
               (51, 999), (54, 1047), (56, 1084), (58, 1132), (61, 1182), (62, 1210)]),
    "loop127": dict(
        beat=0.4716, lead=0.115, end=76.5, pulses=[68, 72],
        shots=[(0, 0), (12, 161), (17, 251), (19, 293), (23, 353), (25.5, 389), (28, 470), (29, 485), (31, 537), (34, 583), (35.5, 626),
               (36, 662), (39, 707), (41, 746), (42.5, 792), (43.5, 817), (44, 853), (47, 899), (49.5, 936),
               (52, 999), (55, 1045), (57.5, 1082), (60, 1134), (63, 1182), (64, 1210)]),
}

def main():
    here = os.path.dirname(os.path.abspath(__file__)); fr = os.path.join(here, "media", "fr")
    name = sys.argv[2] if len(sys.argv) > 2 else "strangers"; T = TRACKS[name]
    if len(glob.glob(fr + "/*.jpg")) < 1300:
        os.makedirs(fr, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", sys.argv[1], "-vf", "scale=1080:1920:flags=lanczos", "-q:v", "1", fr + "/f%05d.jpg"], check=True)
    at = lambda b: 0.0 if b == 0 else round(T["lead"] + b * T["beat"], 4)
    dur = round(at(T["end"]), 2); shots = []
    for i, (b, f0) in enumerate(T["shots"]):
        t0 = at(b); t1 = at(T["shots"][i + 1][0]) if i + 1 < len(T["shots"]) else dur
        fin, _, note = STYLE[i]
        shots.append(dict(i=i, t0=t0, t1=t1, f0=f0, fmax=HOLD.get(i, f0 + int((t1 - t0) * 30 + 1e-6)), fin=fin, out=STYLE[i + 1][1] if i + 1 < len(STYLE) else "", flash=FLASH.get(i, 0), note=note))
    cut = dict(track=name, dur=dur, endAt=shots[-1]["t0"], pulses=[at(b) for b in T["pulses"]], beat=T["beat"], lead=T["lead"], shots=shots)
    open(os.path.join(here, "media", "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
    json.dump(cut, open(os.path.join(here, "media", "cut.json"), "w"))
    for s in shots: print("%6.3f-%6.3f  frames %4d-%4d  in %-6s out %-6s %s" % (s["t0"], s["t1"], s["f0"], s["fmax"], s["fin"], s["out"], s["note"]))
    print(name, "length", dur)

if __name__ == "__main__": main()
