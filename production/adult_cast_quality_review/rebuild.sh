#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p raster/work
g++ -O3 -fPIC -shared -ffast-math -std=c++17 -fopenmp raster/src/raster.cpp -o raster/work/raster.so
if [[ $# == 0 ]]; then set -- dronavarma devadatta guru king kalanemi gatekeeper wind_master guard spy scribe delegate boatman announcer; fi
for r in "$@"; do python3 build.py "$r"; done
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python native.py -- "$@"
python3 make_review.py
