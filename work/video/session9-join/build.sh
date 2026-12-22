#!/bin/bash
# Builds the reel end to end:  ./build.sh <original skit .mp4> <group clip .mov> <voiceover .mp3>
#   prep.py (caption times, end card clip) -> render.js (transparent overlay frames + end card) -> audio.py
#   -> the overlay is laid over the untouched skit, the end card is encoded the same way, and the two are joined: out/ai-baithak-creativity-ya-cheating-session9-1080x1920.mp4
set -e
cd "$(dirname "$0")"
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
python3 prep.py "$1" "$2" "$3"
node render.js video
python3 audio.py "$1" "$3"
N=$(python3 -c "import json;print(json.load(open('media/cut.json'))['skitFrames'])")
X="-c:v libx264 -profile:v high -pix_fmt yuv420p -crf 15 -preset slow -maxrate 16M -bufsize 32M -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
# part 1: the skit with the overlay on top. Its pixels are only tagged BT.709 (it is HD with no colour tags), not converted.
ffmpeg -loglevel error -y -i "$1" -framerate 30 -i out/frames/f%05d.png \
  -filter_complex "[0:v]fps=30,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[s];[1:v]format=rgba[o];[s][o]overlay=0:0:format=auto:shortest=1,format=yuv420p[v]" \
  -map "[v]" -frames:v "$N" $X -f mpegts out/a.ts
# part 2: the end card (opaque frames), encoded with the same settings
ffmpeg -loglevel error -y -framerate 30 -start_number "$N" -i out/frames/f%05d.png \
  -vf "scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p" $X -f mpegts out/b.ts
# join the two without re-encoding and add the soundtrack
ffmpeg -loglevel error -y -i "concat:out/a.ts|out/b.ts" -i out/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k \
  -movflags +faststart -shortest out/ai-baithak-creativity-ya-cheating-session9-1080x1920.mp4
rm -f out/a.ts out/b.ts
rm -rf out/frames
echo done
