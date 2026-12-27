#!/bin/bash
set -euo pipefail
cd /workspace/scratch/06e52428a14f/prop_review/cinematic_v2
while ! grep -q FINAL_67_NATIVE_STUDIO_SAVED resume_shadow.log; do
  if grep -q 'Traceback\|Error: script failed' resume_shadow.log; then echo 'Stopped: source render failure, inspect resume_shadow.log'; exit 2; fi
  sleep 30
done
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
blender -b --factory-startup -t 2 --python-exit-code 1 --python patch_final_lotus.py > all/final_lotus.log 2>&1
blender -b --factory-startup -t 1 --python-exit-code 1 --python audit_cinematic.py > all/geometry_audit.log 2>&1
python review_cinematic.py > all/review_qa.log
cd all
../validate_cinematic mesh_qa.bin > cpp_geometry_validation.csv
node verify_three.mjs > three_geometry_validation.json
echo ALL_PROP_STUDIO_VALIDATION_READY
