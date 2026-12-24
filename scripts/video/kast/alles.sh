#!/bin/bash
# alles.sh <map> <naam...>: eindversies na elkaar (samen meer dan twee tegelijk liet een render hangen)
M=$1; shift; D="$(cd "$(dirname "$0")" && pwd)"; for n in "$@"; do perl -e 'alarm 200; exec @ARGV' $D/maak.sh $n $M/$n.mp4 || echo "MISLUKT $n"; done
