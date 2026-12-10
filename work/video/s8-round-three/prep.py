"""Prepare the media that only roundthree.html needs. Run ../s8-next-time/prep.py and
../s8-not-a-lecture/prep.py first: this film reuses their clips, photos and speaker photos.

  python3 prep.py <folder holding s5p/ s7p/> <folder holding the speaker photos 13.jpg .. 18.jpg>

Writes media/duo/da..de.jpg: orange halftone posters made from session photos, 1080x1920.
Writes media/sp/sp1..sp4.jpg: the speaker photos, softened and graded orange so the face is not prominent
(heavier than the light grade in ../s8-not-a-lecture, lighter than the full halftone posters).
media/ shows real attendees, so it is gitignored (the repository is public).
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, NEW = sys.argv[1], sys.argv[2]
M = os.path.join(HERE, "media", "duo")
SP = os.path.join(HERE, "media", "sp")
SPEAKER = {"sp1": "18.jpg", "sp2": "15.jpg", "sp3": "13.jpg", "sp4": "14.jpg"}
# name -> (photo, crop box at 9:16)
DUO = {"da": ("s5p/p20.jpg", (1000, 0, 1900, 1600)), "db": ("s7p/p48.jpg", (860, 0, 1760, 1600)),
       "dc": ("s7p/p57.jpg", (188, 0, 2213, 3600)), "dd": ("s5p/p14.jpg", (760, 0, 1660, 1600)),
       "de": ("s5p/p11.jpg", (700, 0, 1600, 1600))}

def halftone(im, pitch=13, angle=28):
    g = ImageOps.autocontrast(im.convert("L").filter(ImageFilter.GaussianBlur(3)), cutoff=2)
    a = np.clip((np.asarray(g, dtype=np.float32) / 255.0 - 0.5) * 1.25 + 0.5, 0, 1)
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.deg2rad(angle)
    u, v = xx * np.cos(t) + yy * np.sin(t), -xx * np.sin(t) + yy * np.cos(t)
    thr = (np.cos(2 * np.pi * u / pitch) + np.cos(2 * np.pi * v / pitch)) / 4 + 0.5
    tone = (np.clip((a - thr) * 9 + 0.5, 0, 1) * 0.8 + a * 0.2)[..., None]
    lo, mid, hi = np.array([13, 13, 13.]), np.array([214, 112, 12.]), np.array([250, 156, 38.])
    rgb = np.where(tone < 0.5, lo + (mid - lo) * (tone / 0.5), mid + (hi - mid) * ((tone - 0.5) / 0.5))
    return Image.fromarray(rgb.astype(np.uint8))

os.makedirs(M, exist_ok=True)
for name, (rel, box) in DUO.items():
    im = Image.open(os.path.join(SRC, rel)).convert("RGB").crop(box).resize((1080, 1920), Image.LANCZOS)
    halftone(im).save(os.path.join(M, name + ".jpg"), quality=92)
    print(name)

def soften(im, amount=0.68, dots=0.36, blur=4.5, pitch=11, angle=28):
    """Slight blur, a strong orange duotone mixed over the photo, and a visible dot screen."""
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.7)).enhance(1.1)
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

os.makedirs(SP, exist_ok=True)
for name, f in SPEAKER.items():
    soften(Image.open(os.path.join(NEW, f)).convert("RGB")).save(os.path.join(SP, name + ".jpg"), quality=92)
    print(name)
