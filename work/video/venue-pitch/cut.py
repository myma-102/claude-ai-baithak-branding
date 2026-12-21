"""Edit list for the re-cut of the venue-partnership reel.

  python3 cut.py <original reel .mp4>

The original reel (phone lock-screen hook, six sessions with their titles, "host our next session" end card) is
the only footage source: its frames are extracted to media/fr/ and re-timed here to a different track, with its
own transition frames (blurs, colour flashes) left out and new transitions added in reel.html.

Track: the 120 BPM reference used for the "50 strangers" reel, shortened (see audio.py). On this timeline:
   0.00- 6.00  sung intro, no drums      -> the phone hook (its last frame is held; it is static by then)
   6.00-17.50  drop (23 beats)           -> Beyond ChatGPT (7), LinkedIn Optimization (8), Build your first AI agent (8)
  17.50-22.00  second drop (9 beats)     -> KYS stall
  22.00-25.50  the track thins (7 beats) -> Build your first app with AI
  25.50-31.00  last drop (11 beats)      -> Build with Claude
  31.00-36.16  3 more beats, the final hit at 33.19, tail -> end card
Every cut is on a beat (0.5 s) or, for the two shortest shots, a half beat.
"""
import os, sys, json, subprocess, glob

DUR, END_AT, LAST_HIT = 36.16, 31.0, 33.19
# (start second, first frame of the shot in the original (0-based), how it comes in, how the shot before it goes out, note)
#   in:  zoom = pulls back from a blurred close-up, whip* = slides in with motion blur, spin, punch, tilt, dip (from black), mix (dissolve), push
SHOTS = [
    (0.0, 0, "none", "", "phone hook"),
    (6.0, 161, "zoom", "zoom", "Beyond ChatGPT, Karachi University: the hall"),
    (8.5, 251, "whipL", "whipL", "the group photo"),
    (9.5, 293, "spin", "spin", "LinkedIn Optimization, SZABIST"),
    (11.5, 353, "punch", "", ""),
    (12.5, 389, "whipR", "whipR", ""),
    (13.5, 470, "dip", "dip", "Build your first AI agent, Colabs"),
    (14.0, 485, "punch", "", ""),
    (15.0, 537, "whipU", "whipU", ""),
    (16.5, 583, "tilt", "", ""),
    (17.25, 626, "punch", "", ""),
    (17.5, 662, "zoom", "", "KYS stall, Expo Center"),
    (19.0, 707, "whipL", "whipL", ""),
    (20.0, 746, "punch", "", ""),
    (21.0, 792, "tilt", "", ""),
    (21.75, 817, "punch", "", ""),
    (22.0, 853, "mix", "", "Build your first app with AI, Kitab Ghar"),
    (23.5, 902, "push", "", ""),
    (24.5, 936, "mix", "", ""),
    (25.5, 999, "zoom", "zoom", "Build with Claude, Colabs"),
    (27.0, 1047, "whipR", "whipR", ""),
    (28.0, 1084, "punch", "", ""),
    (29.0, 1132, "spin", "spin", ""),
    (30.5, 1182, "whipU", "whipU", ""),
    (31.0, 1210, "zoom", "zoom", "end card"),
]
FLASH = {6.0: .75, 9.5: .55, 14.0: .3, 17.5: .8, 25.5: .8, 31.0: .85}      # white flash on these cuts
HOLD = {0: 148, 24: 1332}                                                   # last usable frame of the hook and of the end card

def main():
    here = os.path.dirname(os.path.abspath(__file__)); fr = os.path.join(here, "media", "fr")
    if len(glob.glob(fr + "/*.jpg")) < 1300:
        os.makedirs(fr, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", sys.argv[1], "-vf", "scale=1080:1920:flags=lanczos", "-q:v", "1", fr + "/f%05d.jpg"], check=True)
    shots = []
    for i, (t0, f0, fin, fout, note) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR
        shots.append(dict(i=i, t0=t0, t1=t1, f0=f0, fmax=HOLD.get(i, f0 + int(round((t1 - t0) * 30)) - 1), fin=fin, out=SHOTS[i + 1][3] if i + 1 < len(SHOTS) else "", flash=FLASH.get(t0, 0), note=note))
    cut = dict(dur=DUR, endAt=END_AT, lastHit=LAST_HIT, shots=shots)
    open(os.path.join(here, "media", "cut.js"), "w").write("window.CUT=" + json.dumps(cut) + ";")
    json.dump(cut, open(os.path.join(here, "media", "cut.json"), "w"))
    for s in shots: print("%5.2f-%5.2f  frames %4d-%4d  in %-6s out %-6s %s" % (s["t0"], s["t1"], s["f0"], s["fmax"], s["fin"], s["out"], s["note"]))

if __name__ == "__main__": main()
