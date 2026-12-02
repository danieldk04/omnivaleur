#!/bin/bash
# bash run_puppet.sh <naam>... : wacht op de decors, knipt uit, rendert, geluid, mix. Draai in de werkmap met ~/cut-venv en de kit-venv.
KIT=~/claude-animation-skills/kit/.venv/bin/python
for N in "$@"; do
  until ls assets_c/$N/bg-*.png 2>/dev/null | wc -l | grep -q 2; do sleep 10; done; sleep 3
  ~/cut-venv/bin/python cutout.py $N 2>&1 | grep knip
  ST=$(python3 -c "import json;print(json.load(open('week49c-direct.json'))['$N']['stijl'])")
  ~/cut-venv/bin/python puppet.py $N > out/$N.log 2>&1 && $KIT audio2.py $N $ST && bash mix2.sh $N
done
