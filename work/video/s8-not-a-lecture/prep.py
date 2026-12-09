"""Prepare the media that only notalecture.html needs. Run ../s8-next-time/prep.py first: this film reuses
its clips and photos from ../s8-next-time/media.

  python3 prep.py <folder holding s5v/> <folder holding the speaker photos 13.jpg .. 18.jpg>

Writes media/sp/sp1..sp4.jpg (speaker photos with a light warm grade: the person stays recognisable) and
media/v/build (one more clip). media/ shows real people, so it is gitignored (the repository is public).
"""
import os, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, NEW = sys.argv[1], sys.argv[2]
M = os.path.join(HERE, "media")
SPEAKER = {"sp1": "18.jpg", "sp2": "15.jpg", "sp3": "13.jpg", "sp4": "14.jpg"}

def grade(im, amount=0.36, dots=0.14, pitch=9, angle=28):
    """A light brand grade: mostly the real photo, a little orange duotone, a faint dot screen."""
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 60, 2))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.92)).enhance(1.08)
    a = np.asarray(im, dtype=np.float32) / 255.0
    g = np.asarray(ImageOps.autocontrast(im.convert("L"), cutoff=1), dtype=np.float32)[..., None] / 255.0
    lo, mid, hi = np.array([13, 13, 13.]) / 255, np.array([214, 112, 12.]) / 255, np.array([255, 196, 120.]) / 255
    duo = np.where(g < 0.55, lo + (mid - lo) * (g / 0.55), mid + (hi - mid) * ((g - 0.55) / 0.45))
    out = a * (1 - amount) + duo * amount
    h, w = g.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.deg2rad(angle)
    u, v = xx * np.cos(t) + yy * np.sin(t), -xx * np.sin(t) + yy * np.cos(t)
    scr = ((np.cos(2 * np.pi * u / pitch) + np.cos(2 * np.pi * v / pitch)) / 4 + 0.5)[..., None]
    out = out * (1 - dots * (1 - scr) * (1 - g))          # dots only show in the darker areas
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))

os.makedirs(os.path.join(M, "sp"), exist_ok=True)
for name, f in SPEAKER.items():
    grade(Image.open(os.path.join(NEW, f)).convert("RGB")).save(os.path.join(M, "sp", name + ".jpg"), quality=93)
d = os.path.join(M, "v", "build"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
vf = ("fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
      "unsharp=7:7:0.9:5:5:0.0,eq=contrast=1.06:saturation=1.12")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2.4", "-t", "2.2", "-i", os.path.join(SRC, "s5v/v05.mp4"),
                "-vf", vf, "-q:v", "3", os.path.join(d, "f%04d.jpg")], check=True)
print("build", len(os.listdir(d)), "frames")
