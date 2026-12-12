"""Fetch and prepare the footage for the session recap reels.

  python3 prep.py <scratch folder with lst/all.json (the Drive listing) and drive/ (downloaded clips)> [session ...]

Photos are fetched from Drive at 2400 px (by listing index) or copied from drive/ (Session 5). Clips become
30 fps, 1080x1920 frame sequences of 2.3 s. Writes media/s<N>/ph/*.jpg, media/s<N>/v/<tag><i>/f0001.jpg ... and
media/manifest.js, which tells reel.html what exists. media/ shows real attendees, so it is gitignored.
"""
import json, os, subprocess, sys, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageOps, ImageFilter
from sessions import SESSIONS

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = sys.argv[1]
ONLY = [int(x) for x in sys.argv[2:]] or sorted(SESSIONS)
FILES = json.load(open(os.path.join(SCR, "lst", "all.json")))
M = os.path.join(HERE, "media")
LEN = 2.3

def photo(args):
    n, ref, dark = args
    d = os.path.join(M, "s%d" % n, "ph"); os.makedirs(d, exist_ok=True)
    name = str(ref).replace("/", "_"); dst = os.path.join(d, name + ".jpg")
    if not os.path.exists(dst):
        raw = dst + ".raw"
        if isinstance(ref, int):
            subprocess.run(["curl", "-sS", "-L", "--max-time", "120", "-o", raw, "https://drive.google.com/thumbnail?id=%s&sz=w2400" % FILES[ref]["id"]], capture_output=True)
        else:
            shutil.copy(os.path.join(SCR, "drive", ref + ".jpg"), raw)
        im = ImageOps.exif_transpose(Image.open(raw)).convert("RGB")
        if dark:
            a = np.asarray(im, dtype=np.float32) / 255.0
            lum = float((a @ np.array([0.299, 0.587, 0.114])).mean())
            if lum < 0.36:
                g = min(1.0, max(0.62, np.log(0.42) / np.log(max(lum, 0.05))))
                im = Image.fromarray((np.clip(a / max(np.percentile(a[::6, ::6], 99.6), 0.6), 0, 1) ** g * 255).astype(np.uint8))
        im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=50, threshold=2)).save(dst, quality=92)
        os.remove(raw)
    w, h = Image.open(dst).size
    return n, name, w, h

def clip(args):
    n, tag, i, (rel, ss, turn) = args
    name = "%s%d" % (tag, i); d = os.path.join(M, "s%d" % n, "v", name)
    if not (os.path.isdir(d) and len(os.listdir(d)) > 40):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        vf = ("transpose=%d," % turn if turn else "") + "fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,unsharp=5:5:0.6:5:5:0.0,eq=contrast=1.05:saturation=1.1"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(LEN), "-i", os.path.join(SCR, "drive", rel), "-vf", vf, "-q:v", "3", os.path.join(d, "f%04d.jpg")], check=True)
    return n, tag, name, len(os.listdir(d))

man = {}
pj, cj = [], []
for n in ONLY:
    s = SESSIONS[n]; man[n] = dict(sub=s["sub"], clips={t: [] for t in s["clips"]}, photos={t: [] for t in s["photos"]}, frames={}, size={})
    for tag, lst in s["photos"].items():
        for ref in lst: pj.append((n, ref, s.get("dark", False)))
    for tag, lst in s["clips"].items():
        for i, c in enumerate(lst): cj.append((n, tag, i, c))
with ThreadPoolExecutor(8) as ex: pr = list(ex.map(photo, pj))
with ThreadPoolExecutor(3) as ex: cr = list(ex.map(clip, cj))
for (n, ref, _), (_, name, w, h) in zip(pj, pr):
    for tag, lst in SESSIONS[n]["photos"].items():
        if ref in lst and name not in man[n]["photos"][tag]: man[n]["photos"][tag].append(name)
    man[n]["size"][name] = [w, h]
for n, tag, name, cnt in cr:
    man[n]["clips"][tag].append(name); man[n]["frames"][name] = cnt
# merge with what other runs prepared
path = os.path.join(M, "manifest.json")
allm = json.load(open(path)) if os.path.exists(path) else {}
allm.update({str(k): v for k, v in man.items()})
json.dump(allm, open(path, "w"))
open(os.path.join(M, "manifest.js"), "w").write("window.MAN=" + json.dumps(allm) + ";\n")
for n in ONLY: print("session", n, {t: len(v) for t, v in man[n]["photos"].items()}, {t: len(v) for t, v in man[n]["clips"].items()})
