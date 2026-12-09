"""Prepare media for nexttime.html.

  python3 prep.py <folder holding s5v/ s5p/ s7p/> <folder holding the speaker photos 13.jpg .. 18.jpg>

Writes media/ph (photos), media/sm (small photos for the wall and the pile), media/duo (orange halftone
versions of the speaker photos, cropped to 1080x1920) and media/v/<name>/f0001.jpg ... (30 fps clips).
media/ shows real attendees, so it is gitignored (the repository is public).
"""
import os, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, NEW = sys.argv[1], sys.argv[2]
M = os.path.join(HERE, "media")

CLIPS = {   # name -> (source clip, start second, length in seconds)
    "wide":   ("s5v/v04.mp4", 3.6, 2.2),
    "crowd":  ("s5v/v18.mp4", 0.2, 2.2),
    "demo":   ("s5v/v09.mp4", 2.4, 2.2),
    "laptop": ("s5v/v19.mp4", 3.6, 2.2),
    "wall":   ("s5v/v01.mp4", 8.6, 2.2),
    "hands":  ("s5v/v25.mp4", 5.6, 2.8),
}
PHOTOS = {
    "s5group": "s5p/p02.jpg", "s7talk": "s7p/p35.jpg", "s7mic": "s7p/p50.jpg", "s7floor": "s7p/p48.jpg",
    "s7c1": "s7p/p38.jpg", "s7c2": "s7p/p39.jpg", "s7c3": "s7p/p43.jpg", "s7group": "s7p/p19.jpg",
}
WALL = ["s5p/p%02d.jpg" % k for k in (1, 4, 5, 6, 8, 9, 11, 12, 13, 14, 16, 18, 19, 20, 22, 24)]
PILE = ["s7p/p%02d.jpg" % k for k in (29, 31, 34, 36, 49, 71, 27, 33)]
# speaker photos: (file, crop box x0,y0,x1,y1 at 9:16). Crops keep the laptop, mic, screen and room, and cut or shrink the face.
DUO = [("18.jpg", (422, 517, 842, 1264)), ("13.jpg", (66, 0, 777, 1264)), ("16.jpg", (140, 268, 700, 1264)),
       ("15.jpg", (190, 360, 698, 1264)), ("14.jpg", (700, 0, 1174, 842)), ("13.jpg", (380, 330, 842, 1151))]

def halftone(im, pitch=13, angle=28):
    """Orange and black halftone: bold shapes stay readable, fine detail such as a face does not."""
    g = ImageOps.autocontrast(im.convert("L").filter(ImageFilter.GaussianBlur(5)), cutoff=2)
    a = np.asarray(g, dtype=np.float32) / 255.0
    a = np.clip((a - 0.5) * 1.25 + 0.5, 0, 1)
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.deg2rad(angle)
    u, v = xx * np.cos(t) + yy * np.sin(t), -xx * np.sin(t) + yy * np.cos(t)
    thr = (np.cos(2 * np.pi * u / pitch) + np.cos(2 * np.pi * v / pitch)) / 4 + 0.5
    dots = np.clip((a - thr) * 9 + 0.5, 0, 1)                 # soft-edged dots
    tone = dots * 0.8 + a * 0.2
    lo, mid, hi = np.array([13, 13, 13.]), np.array([214, 112, 12.]), np.array([250, 156, 38.])
    tt = tone[..., None]
    rgb = np.where(tt < 0.5, lo + (mid - lo) * (tt / 0.5), mid + (hi - mid) * ((tt - 0.5) / 0.5))
    return Image.fromarray(rgb.astype(np.uint8))

for d in ("ph", "sm", "duo"):
    os.makedirs(os.path.join(M, d), exist_ok=True)
for name, rel in PHOTOS.items():
    Image.open(os.path.join(SRC, rel)).convert("RGB").save(os.path.join(M, "ph", name + ".jpg"), quality=92)
for pre, lst in (("w", WALL), ("c", PILE)):
    for k, rel in enumerate(lst):
        im = Image.open(os.path.join(SRC, rel)).convert("RGB"); im.thumbnail((1200, 1200))
        im.save(os.path.join(M, "sm", "%s%02d.jpg" % (pre, k)), quality=90)
for k, (f, box) in enumerate(DUO):
    im = Image.open(os.path.join(NEW, f)).convert("RGB").crop(box).resize((1080, 1920), Image.LANCZOS)
    halftone(im).save(os.path.join(M, "duo", "d%d.jpg" % (k + 1)), quality=92)
for name, (rel, ss, ln) in CLIPS.items():
    d = os.path.join(M, "v", name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    vf = ("fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
          "unsharp=7:7:0.9:5:5:0.0,eq=contrast=1.06:saturation=1.12")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(ln), "-i", os.path.join(SRC, rel),
                    "-vf", vf, "-q:v", "3", os.path.join(d, "f%04d.jpg")], check=True)
    print(name, len(os.listdir(d)), "frames")
