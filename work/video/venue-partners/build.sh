#!/bin/bash
# Builds the reel end to end:  ./build.sh <footage dir> <yunet.onnx> <music file> <voiceover file> <session lines file> <opening and closing lines file>
#   cut.py (shots, face-safe crops, collage, timeline) -> render.js (every frame) -> audio.py
#   -> out/ai-baithak-venue-partners-1080x1920.mp4
set -e
cd "$(dirname "$0")"
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
python3 cut.py "$1" "$2"
node render.js video 98
python3 audio.py "$3" "$4" "$5" "$6"
ffmpeg -loglevel error -y -framerate 30 -i out/frames/f%05d.jpg -i out/audio.wav \
  -vf "scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 15 -preset slow -maxrate 18M -bufsize 36M -r 30 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 256k -movflags +faststart -shortest out/ai-baithak-venue-partners-1080x1920.mp4
rm -rf out/frames
echo done
