"""Prepare media for builds.html: tight crops of group photos from Sessions 2 to 7.

  python3 prep.py <folder holding the downloaded camera originals, named by their index: 0005.jpg ...>

Every picture the film shows is a crop of a camera original, chosen so the frame is full of people, cut
straight from the full-size file (so it stays sharp), and lightly sharpened. Photos from the dim Session 6
hall are brightened with a simple gamma lift. Nothing is generated.
Writes media/c/<name>.jpg. media/ shows real attendees, so it is gitignored (the repository is public).
"""
import os, sys, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
DARK = {1450, 1660, 1672, 1666, 1678}
# shape -> (aspect w/h, output size)
SHAPES = {"P": (9 / 16, (1350, 2400)), "G": (537 / 957, (672, 1196)), "S": (1080 / 636, (1350, 795)), "T": (357 / 477, (446, 596))}
# name: (photo, shape, centre x, centre y, size)   size = share of the photo's height (P, G, T) or width (S)
CROPS = {
 # full-frame crowd and group crops
 "p1660a": (1660, "P", .60, .58, .56), "p551": (551, "P", .42, .56, .50), "p1672": (1672, "P", .50, .60, .62), "p77": (77, "P", .64, .62, .72),
 "p9002": (9002, "P", .20, .58, .60), "p533": (533, "P", .30, .58, .85), "p3122": (3122, "P", .22, .56, .56), "p629": (629, "P", .75, .62, .74),
 "p868": (868, "P", .15, .58, .78), "p1666": (1666, "P", .70, .62, .50), "p364": (364, "P", .45, .55, .90), "p3102": (3102, "P", .76, .56, .56),
 "p1660b": (1660, "P", .54, .56, .50),
 # wide strips, three to a screen
 "s2671": (2671, "S", .50, .50, .96), "s2696": (2696, "S", .52, .52, .96), "s364": (364, "S", .45, .55, .90), "s328": (328, "S", .52, .50, .95),
 "s400": (400, "S", .50, .55, .95), "s11": (11, "S", .45, .45, .95), "s340": (340, "S", .50, .50, .95), "s80": (80, "S", .40, .62, .72), "s5": (5, "S", .45, .52, .95),
 # tall tiles, four to a screen
 "g2831": (2831, "G", .43, .50, 1.0), "g1450": (1450, "G", .50, .50, 1.0), "g3112": (3112, "G", .60, .52, 1.0), "g5": (5, "G", .38, .50, .90),
 "g2786": (2786, "G", .55, .55, .80), "g1678": (1678, "G", .45, .50, .95), "g3107": (3107, "G", .45, .55, .70), "g72": (72, "G", .50, .50, .90),
 "g376": (376, "G", .25, .55, .90), "g3102": (3102, "G", .80, .60, .80), "g2671": (2671, "G", .50, .50, .95), "g2696": (2696, "G", .80, .55, .90),
 # small tiles for the wall behind the logo
 "t01": (5, "T", .33, .45, .70), "t02": (328, "T", .50, .40, .75), "t03": (2671, "T", .60, .40, .70), "t04": (340, "T", .50, .42, .75),
 "t05": (3112, "T", .60, .45, .75), "t06": (11, "T", .30, .35, .70), "t07": (2696, "T", .60, .45, .60), "t08": (364, "T", .35, .50, .70),
 "t09": (400, "T", .40, .50, .70), "t10": (2831, "T", .30, .40, .80), "t11": (72, "T", .45, .42, .60), "t12": (1660, "T", .60, .52, .35),
}
cache = {}
def photo(n):
    if n not in cache:
        im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, "%04d.jpg" % n))).convert("RGB")
        if n in DARK:
            a = np.asarray(im, dtype=np.float32) / 255.0
            lum = float((a @ np.array([0.299, 0.587, 0.114])).mean())
            g = min(1.0, max(0.6, np.log(0.42) / np.log(max(lum, 0.05))))
            a = np.clip(a / max(np.percentile(a[::8, ::8], 99.6), 0.6), 0, 1) ** g
            im = Image.fromarray((a * 255).astype(np.uint8))
        cache.clear(); cache[n] = im          # keep one original in memory at a time
    return cache[n]

out = os.path.join(HERE, "media", "c"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for name, (n, shape, cx, cy, size) in sorted(CROPS.items(), key=lambda kv: kv[1][0]):
    im = photo(n); W, H = im.size; asp, (ow, oh) = SHAPES[shape]
    if shape == "S": w = size * W; h = w / asp
    else: h = size * H; w = h * asp
    if w > W: w, h = W, W / asp
    if h > H: h, w = H, H * asp
    x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h / 2, 0), H - h)
    c = im.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((ow, oh), Image.LANCZOS)
    c.filter(ImageFilter.UnsharpMask(radius=1.3, percent=65, threshold=2)).save(os.path.join(out, name + ".jpg"), quality=94, subsampling=0)
    print("%-8s %4d  source %4dx%-4d -> %dx%d" % (name, n, w, h, ow, oh))
