#!/bin/bash
# Builds the reel end to end:  ./build.sh <original skit .mp4> <group clip .mov> <voiceover .mp3>
#   prep.py (caption times, end card clip) -> render.js (transparent overlay frames + end card) -> audio.py
#   -> the overlay is laid over the untouched skit and encoded once: out/ai-baithak-creativity-ya-cheating-session9-1080x1920.mp4
set -e
cd "$(dirname "$0")"
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
python3 prep.py "$1" "$2" "$3"
node render.js video
python3 audio.py "$1" "$3"
END=$(python3 -c "import json;c=json.load(open('media/cut.json'));print(round(c['dur']-c['t0']+0.2,3))")
ffmpeg -loglevel error -y -i "$1" -framerate 30 -i out/frames/f%05d.png -i out/audio.wav \
  -filter_complex "[0:v]fps=30,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,tpad=stop_mode=clone:stop_duration=$END,format=yuv420p[b];[1:v]format=rgba[o];[b][o]overlay=0:0:format=auto:shortest=1,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 15 -preset slow -maxrate 16M -bufsize 32M \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 256k -movflags +faststart -shortest out/ai-baithak-creativity-ya-cheating-session9-1080x1920.mp4
rm -rf out/frames
echo done
