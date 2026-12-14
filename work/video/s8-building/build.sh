#!/bin/bash
# Builds one reel end to end:  ./build.sh <reel 1|2|3>
#   frames (render.js) -> upbeat track and sound effects (music.py) -> out/ai-baithak-session8-building-with-ai-<name>-1080x1920.mp4
set -e
cd "$(dirname "$0")"
t=$1; names=("" "1-dance-pop" "2-drum-and-bass" "3-hip-hop-bounce")
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
node render.js "$t" video
python3 music.py "$t"
ffmpeg -loglevel error -y -framerate 30 -i "out/t$t/frames/f%05d.jpg" -i "out/t$t.wav" -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 19 -preset slow \
  -c:a aac -b:a 256k -movflags +faststart -shortest "out/ai-baithak-session8-building-with-ai-${names[$t]}-1080x1920.mp4"
rm -rf "out/t$t/frames"
echo "done t$t"
