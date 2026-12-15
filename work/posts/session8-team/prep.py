"""Prepares the carousel photos:  python3 prep.py <folder holding wk/full/NNNN.jpg>
Crops only (no retouching): each photo is turned upright, optionally cropped to a box, and saved at up to 2700 px tall.
NNNN is the file's position in the Drive folder listing; the name on the right is what the slide uses."""
import os, sys
from PIL import Image, ImageOps
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
# name: (listing number, crop box as fractions of the upright photo or None)
PHOTOS = {
    "cover": (1112, None), "everyone": (1030, None), "thanks": (1113, None),
    "p01": (180, (.18, .10, .74, .567)), "p02": (730, None), "p03": (314, None), "p04": (117, None), "p05": (129, None), "p06": (494, None),
    "p08": (908, (.52, .0, 1.0, .90)), "p09": (845, None), "p10": (1113, (.545, .50, .735, .857)), "p11": (1050, None), "p15": (809, None), "p13": (590, None), "p14": (1038, (.375, .03, .625, .50)),
}
for name, (k, box) in PHOTOS.items():
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, "wk/full/%04d.jpg" % k))).convert("RGB")
    if box: w, h = im.size; im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    im.thumbnail((3000, 2800), Image.LANCZOS); im.save(os.path.join(HERE, "assets", name + ".jpg"), quality=92); print(name, im.size)
