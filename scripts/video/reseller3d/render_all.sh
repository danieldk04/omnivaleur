#!/bin/bash
# render_all.sh [namen...]: rendert de Remotion-compositie, maakt het geluid en muxt naar out/r/<naam>-final.mp4 (-15 LUFS)
cd ~/shorts-3d; export REMOTION_TMP=~/remotion-tmp
for n in ${@:-double price time shelf}; do
  python3 ~/Projects/omnivaleur/scripts/video/reseller3d/audio3d.py $n
  npx remotion render src/index.ts R-$n out/r/$n.mp4 --codec h264 --crf 18 --gl=angle --timeout=240000 > out/r/render-$n.log 2>&1
  ffmpeg -y -v error -i out/r/$n.mp4 -i out/r/$n-mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -af loudnorm=I=-15:TP=-1.5:LRA=11 -shortest out/r/$n-final.mp4
  echo "klaar $n" >> out/r/done.log
done
