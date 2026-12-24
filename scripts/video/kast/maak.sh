#!/bin/bash
# maak.sh: volledige versie -> ~/Downloads/omnivaleur-nl-week-53/vaste-prijs.mp4 (stem.py eerst als de stem wijzigt)
D="$(cd "$(dirname "$0")" && pwd)"; cp $D/kit.ts $D/wereld.ts $D/Kast.tsx ~/shorts-3d/src/videos/kast/; python3.13 $D/geluid.py; cd ~/shorts-3d; export REMOTION_TMP=~/remotion-tmp; mkdir -p out/k/leeg
npx remotion render src/videos/kast/Kast.tsx kast out/k/vol.mp4 --public-dir=out/k/leeg --crf 17 --gl=angle --concurrency=6 --log=error > out/k/log.txt 2>&1 || tail -20 out/k/log.txt
ffmpeg -nostdin -y -v error -i out/k/vol.mp4 -i out/k/mix.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-15:TP=-1.5" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart ~/Downloads/omnivaleur-nl-week-53/vaste-prijs.mp4
ls -la ~/Downloads/omnivaleur-nl-week-53/vaste-prijs.mp4
