#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p frames logs/motion
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
roles=(krishna shiva lakshmi ila tata chinni karthik vishakha kalanemi devadatta dronavarma king guru boy child mother healer sister villager boatman messenger scribe guard gatekeeper delegate announcer wind_master attendant elder competitor student traveller karthik_follower spy family_a family_b family_c family_d)
if [ "$#" -gt 0 ];then roles=("$@");fi
printf '%s\n' "${roles[@]}" | xargs -P "${JOBS:-4}" -n 1 bash -c 'blender -b -t 2 --factory-startup --python-exit-code 1 -P src/perform.py -- ./cel frames 48 432 682 2 "$1" > logs/motion/"$1".txt 2>&1 || { cat logs/motion/"$1".txt; exit 1; }; grep ACTOR logs/motion/"$1".txt' _
