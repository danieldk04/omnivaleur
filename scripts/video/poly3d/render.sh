#!/bin/bash
# render.sh <video> [stills]: rendert P-<video> in ~/shorts-3d en muxt de mix (-15 LUFS) naar out/p/<video>-final.mp4
cp "$(cd "$(dirname "$0")" && pwd)"/remotion/*.ts* ~/shorts-3d/src/videos/poly/  # de repo is de bron
cd ~/shorts-3d; export REMOTION_TMP=~/remotion-tmp; n=$1
npx remotion render src/index.ts P-$n out/p/$n.mp4 --codec h264 --crf 18 --gl=angle --timeout=240000 > out/p/render-$n.log 2>&1
ffmpeg -nostdin -y -v error -i out/p/$n.mp4 -i out/p/$n-mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.5 -c:a aac -b:a 192k -shortest -movflags +faststart out/p/$n-final.mp4
echo klaar $n
