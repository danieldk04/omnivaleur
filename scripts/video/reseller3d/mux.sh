#!/bin/bash
# mux.sh <naam>: video + geluid, loudnorm in twee stappen (komt echt op -15 LUFS) en 48 kHz (08-12-2026)
cd ~/shorts-3d; n=$1
M=$(ffmpeg -nostats -i out/r/$n-mix.wav -af loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -v error -i out/r/$n.mp4 -i out/r/$n-mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -af loudnorm=I=-15:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset) -shortest out/r/$n-final.mp4
