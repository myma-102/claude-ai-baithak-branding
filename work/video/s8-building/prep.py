"""Prepares the footage:  python3 prep.py <folder holding s8/v/NNN.mov, s8/p/NNN.jpg and me/p/NNN.jpg>
Writes media/v/<clip>/f0001.jpg... (3.2 s at 30 fps, 1080x1920, iPhone HDR converted to normal colour),
media/ph/<n>.jpg and media/manifest.js. Nothing is generated or retouched: crops, resizing and colour conversion only."""
import os, sys, subprocess, json, glob, concurrent.futures as cf
from PIL import Image, ImageOps
from footage import CLIPS, PHOTOS, MINE, GROUPS
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, "media")
SDR = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.08"
def clip(c):
    name, k, start = c; d = os.path.join(M, "v", name); os.makedirs(d, exist_ok=True)
    if len(glob.glob(d + "/*.jpg")) < 90:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-t", "3.2", "-i", os.path.join(SRC, "s8/v/%03d.mov" % k),
                        "-vf", SDR + ",fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-q:v", "3", d + "/f%04d.jpg"], check=True)
    return name, len(glob.glob(d + "/*.jpg"))
def photo(k):
    mine = isinstance(k, str); name = k if mine else str(k)                  # "m12" / "g59": photo 12 / 59 of the organiser's own folder
    out = os.path.join(M, "ph", name + ".jpg"); os.makedirs(os.path.dirname(out), exist_ok=True)
    src = os.path.join(SRC, "me/p/%03d.jpg" % int(k[1:])) if mine else os.path.join(SRC, "s8/p/%03d.jpg" % k)
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB"); im.thumbnail((2200, 2200), Image.LANCZOS); im.save(out, quality=90)
    return name, list(im.size)
with cf.ThreadPoolExecutor(4) as ex:
    frames = dict(ex.map(clip, CLIPS)); size = dict(ex.map(photo, sorted({k for v in PHOTOS.values() for k in v}) + ["m%d" % k for k in MINE] + ["g%d" % k for k in GROUPS]))
man = dict(frames=frames, size=size, photos={t: [str(k) for k in v] for t, v in PHOTOS.items()})
open(os.path.join(M, "manifest.js"), "w").write("window.MAN=" + json.dumps(man) + ";")
print(frames); print(len(size), "photos")
