"""Prepare media for recap.html from the downloaded Drive files.

  python3 prep.py <folder holding s5v/ s5p/ s7p/>

Writes media/ph/*.jpg (photos) and media/v/<name>/f0001.jpg ... (30 fps frame sequences, 1080x1920).
media/ shows real attendees, so it is gitignored (the repository is public).
"""
import os, subprocess, sys, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
M = os.path.join(HERE, "media")

# name -> (source clip, start second, length in seconds)
CLIPS = {
    "room":   ("s5v/v22.mp4", 1.6, 3.2),   # the empty venue
    "wide":   ("s5v/v04.mp4", 3.6, 2.4),   # full room, sign overhead
    "demo":   ("s5v/v09.mp4", 2.4, 2.6),   # presenter at the screen, crowd on the floor
    "laptop": ("s5v/v05.mp4", 2.4, 2.4),   # people building on laptops
    "wall":   ("s5v/v01.mp4", 8.6, 2.4),   # the ideas wall
    "hands":  ("s5v/v25.mp4", 5.6, 2.8),   # circle, hands go up
    "screen": ("s5v/v03.mp4", 2.6, 2.2),   # pointing at the big screen
}
# name -> source photo
PHOTOS = {
    "s5group": "s5p/p02.jpg", "s5hands": "s5p/p05.jpg", "s5demo": "s5p/p20.jpg",
    "s7talk": "s7p/p35.jpg", "s7mic": "s7p/p50.jpg", "s7floor": "s7p/p48.jpg",
    "s7a": "s7p/p57.jpg", "s7b": "s7p/p60.jpg", "s7c": "s7p/p63.jpg",
    "s7c1": "s7p/p38.jpg", "s7c2": "s7p/p39.jpg", "s7c3": "s7p/p43.jpg",
    "s7group": "s7p/p19.jpg",
}

os.makedirs(os.path.join(M, "ph"), exist_ok=True)
for name, rel in PHOTOS.items():
    im = Image.open(os.path.join(SRC, rel)).convert("RGB")
    im.save(os.path.join(M, "ph", name + ".jpg"), quality=92)

for name, (rel, ss, ln) in CLIPS.items():
    d = os.path.join(M, "v", name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    vf = ("fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
          "unsharp=7:7:0.9:5:5:0.0,eq=contrast=1.06:saturation=1.12")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(ln), "-i", os.path.join(SRC, rel),
                    "-vf", vf, "-q:v", "3", os.path.join(d, "f%04d.jpg")], check=True)
    print(name, len(os.listdir(d)), "frames")
