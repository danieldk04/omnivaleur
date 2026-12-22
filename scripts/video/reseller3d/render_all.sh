#!/bin/bash
# render_all.sh [namen...]: rendert de Remotion-compositie, maakt het geluid en muxt naar out/r/<naam>-final.mp4 (-15 LUFS)
cd ~/shorts-3d; export REMOTION_TMP=~/remotion-tmp
for n in ${@:-double price time shelf}; do
  python3 ~/Projects/omnivaleur/scripts/video/reseller3d/audio3d.py $n
  npx remotion render src/index.ts ${COMPPREFIX:-R}-$n out/r/$n.mp4 --codec h264 --crf 18 --gl=angle --timeout=240000 > out/r/render-$n.log 2>&1
  bash ~/Projects/omnivaleur/scripts/video/reseller3d/mux.sh $n
  echo "klaar $n" >> out/r/done.log
done
exit 0
