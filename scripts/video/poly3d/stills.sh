#!/bin/bash
# stills.sh <video> [uit.jpg]: rendert klein en zet één beeld per shot op een tegelblad (kwaliteitspoort).
n=$1; uit=${2:-$HOME/shorts-3d/out/p/st-$n.jpg}; [[ $uit = /* ]] || uit=$PWD/$uit
cp "$(cd "$(dirname "$0")" && pwd)"/remotion/*.ts* ~/shorts-3d/src/videos/poly/
cd ~/shorts-3d; export REMOTION_TMP=~/remotion-tmp; mkdir -p out/p/st-$n
npx remotion render src/index.ts P-$n out/p/st-$n/v.mp4 --scale=0.4 --gl=angle --timeout=240000 > out/p/st-$n/log 2>&1 || { tail -20 out/p/st-$n/log; exit 1; }
F=$(python3 -c "
import json;s=json.load(open('src/videos/poly/specs/$n.json'))['spec']
print('+'.join('eq(n\\\\,%d)'%int((x['a']+min(x['b'],s['total']/30))/2*30) for x in s['shots']), len(s['shots']))
")
read sel cnt <<< "$F"
ffmpeg -nostdin -y -v error -i out/p/st-$n/v.mp4 -vf "select='$sel',scale=270:-1,tile=5x$(( (cnt+4)/5 ))" -frames:v 1 -vsync 0 "$uit" && echo "$uit"
