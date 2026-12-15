#!/bin/bash
# Builds one talking reel end to end:  ./build.sh <interviews|voxpop|skit|tips>
#   (prep.py first) frames (render.js) -> sound (audio.py) -> out/ai-baithak-session8-<name>-1080x1920.mp4
set -e
cd "$(dirname "$0")"
id=$1; declare -A names=([interviews]="reactions" [voxpop]="cheating-or-creativity-vox-pop" [skit]="creativity-ya-cheating-skit" [tips]="speaker-tips")
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
node render.js "$id" video
python3 audio.py "$id"
ffmpeg -loglevel error -y -framerate 30 -i "out/$id/frames/f%05d.jpg" -i "out/$id.wav" -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 19 -preset slow \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "out/ai-baithak-session8-${names[$id]}-1080x1920.mp4"
rm -rf "out/$id/frames"
echo "done $id"
