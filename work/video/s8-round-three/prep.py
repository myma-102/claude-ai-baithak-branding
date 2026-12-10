"""Prepare the media that only roundthree.html needs. Run ../s8-next-time/prep.py and
../s8-not-a-lecture/prep.py first: this film reuses their clips, photos and speaker photos.

  python3 prep.py <folder holding s5p/ s7p/>

Writes media/duo/da..de.jpg: orange halftone posters made from session photos, 1080x1920.
media/ shows real attendees, so it is gitignored (the repository is public).
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
M = os.path.join(HERE, "media", "duo")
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
