#!/usr/bin/env bash
# Run in a private working copy of the unpacked kit.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"
mkdir -p work art
compile_renderer(){
  "${CXX:-g++}" -O3 -fPIC -shared -ffast-math -std=c++17 -fopenmp src/raster.cpp -o work/raster.so
}
case "${1:-proof}" in
  build)
    test ! -e art/Ammamma.blend || { echo 'Keep the existing model. Use a fresh copy for a new build.'; exit 1; }
    compile_renderer
    python3 src/prepare.py
    blender -b --disable-autoexec -t 5 --python-exit-code 1 -P src/native.py
    ;;
  proof)
    if [[ ! -s art/Ammamma.blend ]]; then
      blender -b --disable-autoexec -t 5 --python-exit-code 1 -P src/native.py
    fi
    compile_renderer
    bash evaluate 2 51 85 136 166 228 275 282 307 309
    python3 src/viewer.py
    python3 src/still.py 2
    blender -b --factory-startup -t 2 --python-exit-code 1 -P src/check_contact.py -- 2 51 85 136 166 228 275 282 307 309
    ;;
  motion|studio)
    test -f art/Ammamma.blend || { echo 'Run bash rebuild.sh proof first.'; exit 1; }
    test -f work/raster.so || compile_renderer
    bash evaluate
    blender -b --factory-startup -t 2 --python-exit-code 1 -P src/check_contact.py
    if [[ "$1" == studio ]]; then
      test -f ../studio/codezero_v6/runtime.py || { echo 'Install the ARKIES runtime at ../studio/codezero_v6 or run the motion command.'; exit 1; }
      python3 src/movie.py
    else
      test ! -e art/Ammamma_Motion.mp4 || { echo 'Move the previous movie to a backup folder first.'; exit 1; }
      python3 src/local_review.py
    fi
    python3 src/check_delivery.py
    ;;
  *) echo "usage: bash rebuild.sh {proof|build|motion|studio}"; exit 2 ;;
esac
