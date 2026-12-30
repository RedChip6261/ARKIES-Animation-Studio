#!/bin/bash
# Generate the review from the editable assets in an extracted working copy.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 JOBS="${JOBS:-2}"
mkdir -p cache art logs/motion frames output
test "$(find models -maxdepth 1 -type f -name '*.blend' | wc -l)" = 36 || { echo "Extract all three groups into this folder first."; exit 1; }
g++ -std=c++20 -O3 -ffast-math src/cel.cpp -o cel
node src/leads.cjs 48 action
python3 src/cache.py 48
actors=()
for path in models/*.blend;do actors+=("$(basename "$path" .blend)");done
blender -b -t 2 --factory-startup --python-exit-code 1 -P src/cache.py -- 1:2 "${actors[@]}"
bash src/stills.sh $(cat roles)
python3 src/turn.py
python3 src/reader.py
bash src/render_movie.sh
python3 src/assemble.py output/Adrishya_Agni_Cast_Motion.mp4 22
