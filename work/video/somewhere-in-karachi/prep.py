"""Prepare media for karachi.html.

  python3 prep.py <folder holding hd/IMG_8962.MOV, s5p/ and s7p/>

Writes media/v/intro/f0001.jpg ... (the Full HD opening clip, 30 fps) and media/ph/01.jpg .. 20.jpg.
Photos 6 and 13 are the softened speaker photos made by ../s8-round-three/prep.py, so run that first.
media/ shows real attendees, so it is gitignored (the repository is public).
"""
import os, subprocess, sys, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
M = os.path.join(HERE, "media")
PHOTOS = ["s5p/p02", "s7p/p48", "s5p/p17", "s7p/p36", "s5p/p05", "sp2", "s5p/p20", "s7p/p57", "s5p/p14", "s7p/p38",
          "s7p/p71", "s5p/p08", "sp1", "s5p/p01", "s7p/p31", "s5p/p04", "s7p/p63", "s5p/p11", "s7p/p02", "s7p/p19"]
SPEAKER = os.path.join(HERE, "..", "s8-round-three", "media", "sp")      # softened speaker photos

os.makedirs(os.path.join(M, "ph"), exist_ok=True)
for k, rel in enumerate(PHOTOS):
    src = os.path.join(SPEAKER, rel + ".jpg") if rel.startswith("sp") else os.path.join(SRC, rel + ".jpg")
    Image.open(src).convert("RGB").save(os.path.join(M, "ph", "%02d.jpg" % (k + 1)), quality=92)
d = os.path.join(M, "v", "intro"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "4.6", "-i", os.path.join(SRC, "hd/IMG_8962.MOV"),
                "-vf", "fps=30,scale=1080:1920:flags=lanczos,eq=contrast=1.05:saturation=1.1", "-q:v", "2",
                os.path.join(d, "f%04d.jpg")], check=True)
print("intro", len(os.listdir(d)), "frames")
