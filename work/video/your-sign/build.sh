#!/bin/bash
# Builds the reel end to end:  ./build.sh <reference dir> <interviews dir>
#   lossless frames (render.js) -> soundtrack (audio.py) -> two files in out/:
#     ai-baithak-50-strangers-3-hours-HQ-1080x1920.mp4     the master, for Instagram and for sending as a document
#     ai-baithak-50-strangers-3-hours-whatsapp-720x1280.mp4  under 16 MB, so WhatsApp has little reason to recompress it
# Frames are RGB; they are converted to BT.709 and the file is tagged BT.709, which is what phones and the
# platforms assume for HD video (untagged or BT.601 files can come out with shifted colours).
set -e
cd "$(dirname "$0")"
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
node render.js video png
python3 audio.py "$1" "$2"
IN="-framerate 30 -i out/frames/f%05d.png -i out/audio.wav"
C709="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ffmpeg -loglevel error -y $IN -vf "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" $C709 \
  -c:v libx264 -profile:v high -level 4.2 -preset slower -crf 13 -g 60 -bf 2 -maxrate 24M -bufsize 48M \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest out/ai-baithak-50-strangers-3-hours-HQ-1080x1920.mp4
W="-vf scale=720:1280:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p $C709 -c:v libx264 -profile:v high -level 4.0 -preset slower -b:v 2500k -maxrate 3600k -bufsize 7200k -g 60 -bf 2"
ffmpeg -loglevel error -y $IN $W -pass 1 -passlogfile out/wa -an -f null /dev/null
ffmpeg -loglevel error -y $IN $W -pass 2 -passlogfile out/wa -c:a aac -b:a 128k -ar 48000 -movflags +faststart -shortest out/ai-baithak-50-strangers-3-hours-whatsapp-720x1280.mp4
rm -rf out/frames out/voice out/wa-*
echo done
