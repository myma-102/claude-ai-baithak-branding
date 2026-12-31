#!/bin/bash
# Builds one cut of the reel end to end:  ./build.sh <a|b> <footage dir> <yunet.onnx> <file with the audio>
#   cut.py (shots on the bars of the song, face-safe crops) -> render.js (every frame) -> audio.py
#   -> out/ai-baithak-2027-editorial-<a|b>-1080x1920.mp4
set -e
cd "$(dirname "$0")"
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
python3 cut.py "$1" "$2" "$3"
node render.js "$1" video 98
python3 audio.py "$1" "$4"
ffmpeg -loglevel error -y -framerate 30 -i out/$1/frames/f%05d.jpg -i out/$1/audio.wav \
  -vf "scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 15 -preset slow -maxrate 18M -bufsize 36M -r 30 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 256k -movflags +faststart -shortest out/ai-baithak-2027-editorial-$1-1080x1920.mp4
rm -rf out/$1/frames
echo done
