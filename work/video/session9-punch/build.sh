#!/bin/bash
# Builds the reel end to end:  ./build.sh <original skit .mp4> <session poster image> <voiceover .mp3> <music stem .wav>
#   cut.py (skit frames, per-frame moves, captions, poster) -> render.js (every frame) -> audio.py
#   -> out/ai-baithak-creativity-ya-cheating-session9-punch-1080x1920.mp4
set -e
cd "$(dirname "$0")"
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
python3 cut.py "$1" "$2"
node render.js video 98
python3 audio.py "$1" "$3" "$4"
ffmpeg -loglevel error -y -framerate 30 -i out/frames/f%05d.jpg -i out/audio.wav \
  -vf "scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 15 -preset slow -maxrate 16M -bufsize 32M -r 30 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 256k -movflags +faststart -shortest out/ai-baithak-creativity-ya-cheating-session9-punch-1080x1920.mp4
rm -rf out/frames
echo done
