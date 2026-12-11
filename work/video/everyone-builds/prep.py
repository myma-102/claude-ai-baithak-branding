"""Prepare media for builds.html: group photos from Sessions 2 to 7, mixed groups and groups of women.

  python3 prep.py <folder holding the downloaded camera originals, named by their index: 0005.jpg ...>

Writes media/ph/<index>.jpg for every photo the film uses: the originals, turned upright, resized to 2560 px tall, lightly sharpened.
Photos that came out dark (the Session 6 hall) are brightened with a simple gamma lift. Nothing is generated.
media/ shows real attendees, so it is gitignored (the repository is public).
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
USED = [220, 80, 2671, 376, 328, 3102, 1660, 629, 5, 364, 2831, 533, 1450, 2696, 400, 11, 3112, 1672, 340, 72, 3107, 868, 77,
        551, 2786, 51, 1678, 3122, 9002]          # 9002 is the Session 5 group photo

DARK = {1450, 1678, 1660, 1672}      # Session 6, shot in a dim hall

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
import shutil
shutil.rmtree(os.path.join(HERE, "media", "ph")); os.makedirs(os.path.join(HERE, "media", "ph"))
for n in USED:
    im, lum = prep(os.path.join(SRC, "%04d.jpg" % n), dark=n in DARK)
    im.save(os.path.join(HERE, "media", "ph", "%d.jpg" % n), quality=95, subsampling=0)
    print("%04d  %dx%d  lum %.2f" % (n, im.width, im.height, lum))
