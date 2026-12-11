"""Prepare media for karachi.html.

  python3 prep.py <folder holding hd/IMG_8962.MOV and full/s5p, full/s7p> <folder holding the speaker photos 15.jpg, 18.jpg>

Writes media/v/intro/f0001.jpg ... (the Full HD opening clip, 30 fps) and media/ph/01.jpg .. 20.jpg.
The session photos come from the 6000x4000 camera originals (full/), resized to 2560 px tall and lightly
sharpened: the same pictures, nothing generated. Photos 6 and 13 are the two speaker photos, enlarged,
sharpened and given the orange grade and dot screen (no blur in this film).
media/ shows real people, so it is gitignored (the repository is public).
"""
import os, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, NEW = sys.argv[1], sys.argv[2]
M = os.path.join(HERE, "media")
PHOTOS = ["s5p/p02", "s7p/p48", "s5p/p17", "s7p/p36", "s5p/p05", "sp:15", "s5p/p20", "s7p/p57", "s5p/p14", "s7p/p38",
          "s7p/p71", "s5p/p08", "sp:18", "s5p/p01", "s7p/p31", "s5p/p04", "s7p/p63", "s5p/p11", "s7p/p02", "s7p/p19"]

def session(path, tall=2560):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im = im.resize((round(im.width * tall / im.height), tall), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))

def speaker(path, amount=0.6, dots=0.3, pitch=11, angle=28):
    im = Image.open(path).convert("RGB")
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.4, percent=110, threshold=2))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.75)).enhance(1.1)
    a = np.asarray(im, dtype=np.float32) / 255.0
    g = np.asarray(ImageOps.autocontrast(im.convert("L"), cutoff=1), dtype=np.float32)[..., None] / 255.0
    lo, mid, hi = np.array([13, 13, 13.]) / 255, np.array([214, 112, 12.]) / 255, np.array([255, 190, 104.]) / 255
    duo = np.where(g < 0.55, lo + (mid - lo) * (g / 0.55), mid + (hi - mid) * ((g - 0.55) / 0.45))
    out = a * (1 - amount) + duo * amount
    hh, ww = g.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    t = np.deg2rad(angle)
    u, v = xx * np.cos(t) + yy * np.sin(t), -xx * np.sin(t) + yy * np.cos(t)
    scr = ((np.cos(2 * np.pi * u / pitch) + np.cos(2 * np.pi * v / pitch)) / 4 + 0.5)[..., None]
    out = out * (1 - dots * (1 - scr) * (1.15 - g))
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))

os.makedirs(os.path.join(M, "ph"), exist_ok=True)
for k, rel in enumerate(PHOTOS):
    im = speaker(os.path.join(NEW, rel[3:] + ".jpg")) if rel.startswith("sp:") else session(os.path.join(SRC, "full", rel + ".jpg"))
    im.save(os.path.join(M, "ph", "%02d.jpg" % (k + 1)), quality=95, subsampling=0)
    print("%02d" % (k + 1), rel, im.size)
d = os.path.join(M, "v", "intro"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "4.6", "-i", os.path.join(SRC, "hd/IMG_8962.MOV"),
                "-vf", "fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5:5:5:0.0,eq=contrast=1.05:saturation=1.1", "-q:v", "1",
                os.path.join(d, "f%04d.jpg")], check=True)
print("intro", len(os.listdir(d)), "frames")
