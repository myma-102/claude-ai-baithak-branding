#!/bin/bash
# Builds one recap reel end to end:  ./build.sh <session> <format 1|2|3>
#   frames (render.js) -> music and sound effects (music.py) -> out/ai-baithak-session<N>-recap-<name>-1080x1920.mp4
# All eighteen, three at a time:  for s in 2 3 4 5 6 7; do for t in 1 2 3; do echo "$s $t"; done; done | xargs -P 3 -L 1 ./build.sh
set -e
cd "$(dirname "$0")"
s=$1; t=$2; tag="s$s-t$t"
names=("" "highlights" "in-4-parts" "the-people")
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
node render.js "$s" "$t" video
python3 music.py "$s" "$t"
ffmpeg -loglevel error -y -framerate 30 -i "out/$tag/frames/f%05d.jpg" -i "out/$tag.wav" -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 19 -preset slow \
  -c:a aac -b:a 256k -movflags +faststart -shortest "out/ai-baithak-session$s-recap-${names[$t]}-1080x1920.mp4"
rm -rf "out/$tag/frames"
echo "done $tag"
