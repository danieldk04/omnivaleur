#!/bin/bash
# maak.sh <kast|bank|mok> <uitvoerbestand>: volledige versie (stem.py <naam> eerst als de stem wijzigt)
N=${1:-kast}; UIT=${2:-$HOME/Downloads/$N.mp4}; D="$(cd "$(dirname "$0")" && pwd)"; mkdir -p ~/shorts-3d/out/k/leeg; cp $D/*.ts $D/Kast.tsx ~/shorts-3d/src/videos/kast/; python3.13 $D/geluid.py $N || exit 1; cd ~/shorts-3d; export REMOTION_TMP=~/remotion-tmp
npx remotion render src/videos/kast/Kast.tsx $N out/k/vol-$N.mp4 --public-dir=out/k/leeg --crf 17 --gl=angle --concurrency=5 --log=error > out/k/log-$N.txt 2>&1 || { tail -20 out/k/log-$N.txt; exit 1; }
ffmpeg -nostdin -y -v error -i out/k/vol-$N.mp4 -i out/k/mix-$N.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-15:TP=-1.5" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$UIT"
ls -la "$UIT"
