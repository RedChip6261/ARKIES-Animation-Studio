#!/bin/bash
set -euo pipefail
base=$1; out=$2; p=$3; mkdir -p "$out"
blender -b "$base" -t 2 --python-exit-code 2 -P "$p/native_multilayer_lower_full.py" -- "$out/layer_qa.json" "$(seq -s, 1 24)"
blender -b "$base" -t 2 --python-exit-code 2 -P "$p/reuse_verified_phase.py" -- "$out" "$out/phase_qa.json"
missing=$(python -c 'import json,sys;print(",".join(str(f)for f in json.load(open(sys.argv[1]))["missing"]))' "$out/phase_qa.json")
if [ -n "$missing" ]; then blender -b "$base" -t 2 --python-exit-code 2 -P "$p/native_multilayer_lower_full.py" -- "$out/fallback_qa.json" "$missing"; for f in "$out"/fallback_qa_f*.npz; do mv "$f" "${f/fallback_qa/layer_qa}"; done; fi
blender -b "$base" -t 2 --python-exit-code 2 -P "$p/raw_hem_cache.py" -- "$out"
blender -b "$base" -t 2 --python-exit-code 2 -P "$p/assemble_multi.py" -- "$out" "$out/baseline.blend" attendant
blender -b "$out/baseline.blend" -t 2 --python-exit-code 2 -P "$p/../attendant_tunic_hem_v3.py" -- "$out/final_qa.json" "$out/final.blend"
