#!/bin/bash
# Builds the reel end to end:  ./build.sh <original reel .mp4> <reference track dir> [strangers|loop127]
#   frames of the original (cut.py) -> new frames (render.js) -> soundtrack (audio.py) -> out/ai-baithak-host-our-next-session-<track>-1080x1920.mp4
set -e
cd "$(dirname "$0")"
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
T=${3:-strangers}
python3 cut.py "$1" "$T" > /dev/null
node render.js video 97
python3 audio.py "$2"
ffmpeg -loglevel error -y -framerate 30 -i out/frames/f%05d.jpg -i out/audio.wav -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 16 -preset slow -maxrate 14M -bufsize 28M \
  -c:a aac -b:a 256k -movflags +faststart -shortest "out/ai-baithak-host-our-next-session-$T-1080x1920.mp4"
rm -rf out/frames
echo done
