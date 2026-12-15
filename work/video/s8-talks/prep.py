"""Cuts the footage for the talking reels:  python3 prep.py <folder holding wk/iv/NN.mp4 and s8/v/NNN.mov> [reel ...]
For every segment it writes 30 fps frames (1080x1920) and the matching sound, then media/<reel>/reel.js for the page.
Phone clips are iPhone HDR and are converted to normal colour; nothing is retouched."""
import os, sys, subprocess, json, glob, wave
from reels import REELS
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
SDR = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.08,"
def path(src): return os.path.join(SRC, "wk/iv/%s.mp4" % src[2:]) if src.startswith("iv") else os.path.join(SRC, "s8/v/%s.mov" % src[2:])
for rid in (sys.argv[2:] or REELS):
    r = REELS[rid]; M = os.path.join(HERE, "media", rid); os.makedirs(M, exist_ok=True); t = 0.0; out = []
    for i, s in enumerate(r["segs"]):
        d = os.path.join(M, "s%d" % i); os.makedirs(d, exist_ok=True); dur = round(s["b"] - s["a"], 3); n = int(round(dur * 30))
        if len(glob.glob(d + "/*.jpg")) != n:
            for f in glob.glob(d + "/*.jpg"): os.remove(f)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(s["a"]), "-t", str(dur + .2), "-i", path(s["src"]), "-vf", (SDR if s["src"].startswith("ph") else "format=yuv420p,") +
                            "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-frames:v", str(n), "-q:v", "3", d + "/f%04d.jpg"], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(s["a"]), "-t", str(dur), "-i", path(s["src"]), "-vn", "-ac", "2", "-ar", "48000", os.path.join(M, "s%d.wav" % i)], check=True)
        n = len(glob.glob(d + "/*.jpg"))
        out.append(dict(src=s["src"], t0=round(t, 3), dur=n / 30, n=n, head=s.get("head"), label=s.get("label"), caps=[[round(t + c[0] - s["a"], 3), round(t + c[1] - s["a"], 3), c[2]] for c in s.get("caps", [])]))
        t += n / 30
    score = [[round(out[i]["t0"] + at - r["segs"][i]["a"], 3), c, x] for (i, at, c, x) in r.get("score", [])]
    json.dump(dict(id=rid, tag=r["tag"], hook=r["hook"], end=r["end"], segs=out, score=score), open(os.path.join(M, "reel.json"), "w"), ensure_ascii=False)
    open(os.path.join(M, "reel.js"), "w").write("window.REEL=" + json.dumps(dict(id=rid, tag=r["tag"], hook=r["hook"], end=r["end"], segs=out, score=score), ensure_ascii=False) + ";")
    print(rid, "%.1fs" % t, [o["n"] for o in out])
