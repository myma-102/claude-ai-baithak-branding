"""Cuts the footage for the talking reels:  python3 prep.py <folder holding wk/iv/NN.mp4 and s8/v/NNN.mov> [reel ...]
For every segment it writes 30 fps frames (1080x1920) and the matching sound, then media/<reel>/reel.js for the page.

Sharpness: a punch-in (every second cut inside the same clip) is cut and enlarged here with a good resampler and a light
sharpen, so the page always shows frames one-to-one and never rescales them. Phone clips are iPhone HDR and are converted
to normal colour. Nothing is retouched.

Faces: each segment's frames are scanned for faces, and the hook, subtitles, name plate, tip headline and score are each
put at the position (from a short list) that covers faces least. The face finder is OpenCV's YuNet model: put
face_detection_yunet_2023mar.onnx (from the opencv_zoo project) at <folder>/models/yunet.onnx."""
import os, sys, subprocess, json, glob
import cv2
from reels import REELS
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
SDR = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.08,"
HOOKT = 3.2
def path(src): return os.path.join(SRC, "wk/iv/%s.mp4" % src[2:]) if src.startswith("iv") else os.path.join(SRC, "s8/v/%s.mov" % src[2:])
DET = cv2.FaceDetectorYN_create(os.path.join(SRC, "models/yunet.onnx"), "", (540, 960), 0.6, 0.3, 50)
def faces(files):
    """Face boxes (x0, y0, x1, y1 in 1080x1920 pixels, padded a little) found in a sample of the frames."""
    out = []
    for f in files[::5]:
        _, found = DET.detect(cv2.resize(cv2.imread(f), (540, 960)))
        for (x, y, w, h) in ([] if found is None else [b[:4] for b in found]):
            if w < 28: continue                                            # tiny faces far in the background do not matter
            p = .15 * w; out.append((2 * (x - p), 2 * (y - p * 1.6), 2 * (x + w + p), 2 * (y + h + p)))
    return out
def pick(cands, x0, x1, h, boxes, limit=None, score=False):
    """The candidate top edge whose box covers the least face area; earlier candidates win ties."""
    best = None
    for k, y in enumerate(cands):
        if limit is not None and y + h > limit: continue
        ov = sum(max(0, min(x1, b[2]) - max(x0, b[0])) * max(0, min(y + h, b[3]) - max(y, b[1])) for b in boxes)
        if best is None or ov < best[0] - 1: best = (ov, k, y)
    return (best[0], best[2]) if score else best[2]
for rid in (sys.argv[2:] or REELS):
    r = REELS[rid]; M = os.path.join(HERE, "media", rid); os.makedirs(M, exist_ok=True); t = 0.0; out = []; fb = []
    for i, s in enumerate(r["segs"]):
        d = os.path.join(M, "s%d" % i); os.makedirs(d, exist_ok=True); dur = round(s["b"] - s["a"], 3); n = int(round(dur * 30))
        zoom = 1.0 if not (i and r["segs"][i - 1]["src"] == s["src"]) else (1.0 if out[-1]["zoom"] > 1 else 1.14)       # alternate full frame and punch-in inside one clip
        have = len(glob.glob(d + "/*.jpg")) == n and os.path.exists(os.path.join(d, "zoom%.2f" % zoom))
        vf = (SDR if s["src"].startswith("ph") else "format=yuv420p,") + "fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
        vf += ("crop=iw/%.3f:ih/%.3f:(iw-iw/%.3f)*0.5:(ih-ih/%.3f)*0.38,scale=1080:1920:flags=lanczos,unsharp=5:5:0.7:5:5:0.0" % (zoom, zoom, zoom, zoom)) if zoom > 1 else "unsharp=5:5:0.4:5:5:0.0"
        if not have:
            for f in glob.glob(d + "/*"): os.remove(f)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(s["a"]), "-t", str(dur + .2), "-i", path(s["src"]), "-vf", vf, "-frames:v", str(n), "-q:v", "1", "-qmin", "1", d + "/f%04d.jpg"], check=True)
            open(os.path.join(d, "zoom%.2f" % zoom), "w").close()
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(s["a"]), "-t", str(dur), "-i", path(s["src"]), "-vn", "-ac", "2", "-ar", "48000", os.path.join(M, "s%d.wav" % i)], check=True)
        files = sorted(glob.glob(d + "/*.jpg")); n = len(files); b = faces(files); fb.append((files, b))
        capY = pick([1250, 1300, 1340, 1180, 1100, 1020, 940], 100, 980, 200, [(x0, y0 - 30, x1, y1 - 30) for (x0, y0, x1, y1) in b], 1570)
        o = dict(src=s["src"], t0=round(t, 3), dur=n / 30, n=n, zoom=zoom, head=s.get("head"), label=s.get("label"), capY=capY, faces=len(b),
                 caps=[[round(t + c[0] - s["a"], 3), round(t + c[1] - s["a"], 3), c[2]] for c in s.get("caps", [])])
        if s.get("label"): o["labelY"] = pick([1090, 1000, 910, 820, 730, 640], 56, 640, 160, b, capY + 20)
        if s.get("head"): o["headY"] = pick([320, 250, 640, 740, 840], 56, 780, 300, b, capY)
        out.append(o); t += n / 30
    # the hook: above the subtitles or, if there is room, below them; if every spot covers a face at full size, try it smaller
    hb = faces(fb[0][0][: int(HOOKT * 30)]); c0 = out[0]["capY"]; hook = None
    for sc in (1.0, .82, .68):
        hh = int(len(r["hook"]) * 150 * sc) + 10; ys = [y for y in [330] + list(range(290, 1300, 30)) if y + hh <= c0 - 10] + [y for y in range(c0 + 250, 1600, 30) if y + hh <= 1600]
        if not ys: continue
        ov, y = pick(ys, 90, 990, hh, hb, score=True)
        if hook is None or ov < hook[0] - 1: hook = (ov, y, sc)
        if ov < 1: break
    hookY, hookS = hook[1], hook[2]
    score = [[round(out[i]["t0"] + at - r["segs"][i]["a"], 3), c, x] for (i, at, c, x) in r.get("score", [])]
    scoreY = pick([300, 380, 1150, 1070, 990], 56, 660, 80, [b for (i, s) in enumerate(out) if score and s["t0"] + s["dur"] > score[0][0] for b in fb[i][1]], min(s["capY"] for s in out)) if score else 300
    reel = dict(id=rid, tag=r["tag"], hook=r["hook"], end=r["end"], hookY=hookY, hookS=hookS, hookT=HOOKT, scoreY=scoreY, segs=out, score=score)
    json.dump(reel, open(os.path.join(M, "reel.json"), "w"), ensure_ascii=False)
    open(os.path.join(M, "reel.js"), "w").write("window.REEL=" + json.dumps(reel, ensure_ascii=False) + ";")
    print(rid, "%.1fs" % t, "hook at", hookY, "x%.2f" % hookS, "score at", scoreY, [(o["n"], o["zoom"], "faces %d" % o["faces"], "caps %d" % o["capY"], o.get("labelY"), o.get("headY")) for o in out])
