"""Prepare media for builds.html: 26 photos of women attendees from Sessions 2, 3, 6 and 7.

  python3 prep.py <folder holding the downloaded camera originals, named by their index: 0005.jpg ...>

Writes media/ph/01.jpg .. 26.jpg: the originals, turned upright, resized to 2560 px tall, lightly sharpened.
Photos that came out dark (the Session 6 hall) are brightened with a simple gamma lift. Nothing is generated.
media/ shows real attendees, so it is gitignored (the repository is public).
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
ORDER = [2861, 328, 1142, 5, 2671, 485, 1450, 61, 2831, 340, 1576, 3112, 400, 1360, 11, 2696, 1432, 292, 2786, 51, 1390, 641,
         1678, 3107, 1666, 3122]

DARK = {1142, 1450, 1576, 1360, 1432, 1390, 1678, 1666}      # Session 6, shot in a dim hall

def prep(path, tall=2560, dark=False):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im = im.resize((round(im.width * tall / im.height), tall), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32) / 255.0
    lum = float((a @ np.array([0.299, 0.587, 0.114])).mean())
    if dark:                                         # the dim Session 6 hall: lift the midtones towards a normal exposure
        g = np.log(0.42) / np.log(max(lum, 0.05)); g = min(1.0, max(0.6, g))
        hi = np.percentile(a, 99.6)
        a = np.clip(a / max(hi, 0.6), 0, 1) ** g
        im = Image.fromarray((a * 255).astype(np.uint8))
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)), lum

os.makedirs(os.path.join(HERE, "media", "ph"), exist_ok=True)
for k, n in enumerate(ORDER):
    im, lum = prep(os.path.join(SRC, "%04d.jpg" % n), dark=n in DARK)
    im.save(os.path.join(HERE, "media", "ph", "%02d.jpg" % (k + 1)), quality=95, subsampling=0)
    print("%02d  %04d  %dx%d  lum %.2f" % (k + 1, n, im.width, im.height, lum))
