"""Prepares the carousel photos:  python3 prep.py <folder holding wk/full/NNNN.jpg>
Every photo is cut to its slide's exact pixel size here (2160x2700 for a portrait slide, 2160x1440 for a group photo), so the
page shows it one-to-one and nothing is resized twice. Crop, resize and a light sharpen only: no retouching, nothing generated.
NNNN is the file's position in the Drive folder listing; the name on the left is what the slide uses."""
import os, sys
from PIL import Image, ImageOps, ImageFilter
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
# name: (listing number, optional crop box as fractions of the upright photo, where to anchor the 4:5 cut as (x, y) fractions)
PHOTOS = {
    "cover": (1112, None, None), "everyone": (1030, None, None), "thanks": (1113, None, None),
    "p01": (180, (.18, .10, .74, .567), (.5, .5)), "p02": (730, None, (.5, .2)), "p03": (314, None, (.5, .2)), "p04": (117, None, (.5, .2)), "p05": (129, None, (.5, .2)),
    "p06": (494, None, (.5, .85)), "p08": (908, (.52, .0, 1.0, .90), (.5, .3)), "p09": (845, None, (.5, .1)),
    "p10": (826, (.36, .05, .76, .80), (.5, .5)),               # the front-facing shot of him exists only as a small piece of the group photo, which prints soft
    "p11": (1050, None, (.5, .2)), "p15": (809, None, (.5, .2)), "p13": (590, None, (.5, .4)),
    "p14": (1038, (.335, .0, .665, .62), (.5, .3)),             # cut wide enough to stay sharp; the edges of her neighbours show
}
for name, (k, box, pos) in PHOTOS.items():
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, "wk/full/%04d.jpg" % k))).convert("RGB")
    if box: w, h = im.size; im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    w, h = im.size; tw, th = (2160, 2700) if pos else (2160, 1440); r = tw / th; px, py = pos or (.5, .5)
    if w / h > r: nw = h * r; x0 = (w - nw) * px; im = im.crop((int(x0), 0, int(x0 + nw), h))
    else: nh = w / r; y0 = (h - nh) * py; im = im.crop((0, int(y0), w, int(y0 + nh)))
    src = im.size; im = im.resize((tw, th), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.6, percent=70 if src[0] >= tw else 110, threshold=2))
    im.save(os.path.join(HERE, "assets", name + ".jpg"), quality=96, subsampling=0); print(name, "from", src, "x%.2f" % (tw / src[0]))
