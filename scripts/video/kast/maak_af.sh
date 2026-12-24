#!/bin/bash
# maak_af.sh <naam...>: echte Gemini-stem opnemen, stiltes eruit, volledige video in ~/Downloads/omnivaleur-klaar/. Stopt als de stem niet lukt.
D="$(cd "$(dirname "$0")" && pwd)"; M=~/Downloads/omnivaleur-klaar; mkdir -p $M
for n in "$@"; do (cd $D/../reseller3d && /usr/local/bin/python3 mkvoice_gemini.py nl-$n) || { echo "STEM MISLUKT $n"; continue; }; python3.13 $D/stem.py $n | head -2; $D/maak.sh $n $M/$n.mp4; sleep 25; done
