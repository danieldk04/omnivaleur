#!/bin/bash
# proef.sh: kleine render plus contactbladen (3 beelden per seconde)
D="$(cd "$(dirname "$0")" && pwd)"; cp $D/kit.ts $D/wereld.ts $D/Kast.tsx ~/shorts-3d/src/videos/kast/; cd ~/shorts-3d; export REMOTION_TMP=~/remotion-tmp; mkdir -p out/k/leeg
npx remotion render src/videos/kast/Kast.tsx kast out/k/v.mp4 --public-dir=out/k/leeg --scale=0.35 --gl=angle --concurrency=6 --log=error > out/k/log.txt 2>&1 || tail -25 out/k/log.txt
ffmpeg -nostdin -y -v error -i out/k/v.mp4 -vf "fps=3,scale=190:-1,tile=11x4" out/k/blad%d.jpg; ls out/k
