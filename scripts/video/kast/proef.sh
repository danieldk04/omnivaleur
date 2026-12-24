#!/bin/bash
# proef.sh <kast|bank|mok>: kleine render plus contactbladen (3 beelden per seconde)
N=${1:-kast}; D="$(cd "$(dirname "$0")" && pwd)"; cp $D/*.ts $D/Kast.tsx ~/shorts-3d/src/videos/kast/; cd ~/shorts-3d; export REMOTION_TMP=~/remotion-tmp; mkdir -p out/k/leeg
npx remotion render src/videos/kast/Kast.tsx $N out/k/$N.mp4 --public-dir=out/k/leeg --scale=0.35 --gl=angle --concurrency=4 --log=error > out/k/log-$N.txt 2>&1 || tail -25 out/k/log-$N.txt
rm -f out/k/$N-blad*.jpg; ffmpeg -nostdin -y -v error -i out/k/$N.mp4 -vf "fps=3,scale=190:-1,tile=11x4" out/k/$N-blad%d.jpg; ls out/k | grep "$N-blad"
