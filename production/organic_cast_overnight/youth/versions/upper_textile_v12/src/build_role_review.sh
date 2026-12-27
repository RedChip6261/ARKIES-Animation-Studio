#!/usr/bin/env bash
set -euo pipefail
role="$1"
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
ovm="${OVM_CHECK:-tools/ovm_review/check_quad_mesh.py}"
[ -f "$ovm" ] || { echo "Need pinned OVM native topology review script"; exit 2; }
mkdir -p work
python3 src/organic_cast.py "$role" > work/${role}_final_geometry.log 2>&1
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P src/build_native.py -- "$role" > work/${role}_final_native.log 2>&1
python3 src/render_native.py "$role" > work/${role}_final_render.log 2>&1
blender -b output/$role/${role}_candidate.blend --disable-autoexec -t 2 --python-exit-code 1 -P "$ovm" -- --object 'Anatomy • integrated CC0 body and original head' --strict-closed --require-pass --out output/$role/ovm_skin.json --force > work/${role}_final_ovm.log 2>&1
blender -b output/$role/${role}_candidate.blend --disable-autoexec -t 2 --python-exit-code 1 -P "$ovm" -- --object 'Wardrobe • physically separated leg fabric' --object 'Wardrobe • smoothly tailored collar and sleeves' --object 'Wardrobe • flared continuous woven tunic' --require-pass --out output/$role/ovm_principal_cloth.json --force > work/${role}_final_ovm_cloth.log 2>&1
blender -b output/$role/${role}_candidate.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/solve_contacts.py -- "$role" > work/${role}_final_contacts.log 2>&1
blender -b output/$role/${role}_contact_study.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/verify_contact_actions.py -- "$role" > work/${role}_final_action_readback.log 2>&1
python3 src/render_contact_actions.py "$role"
blender -b output/$role/${role}_contact_study.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/expressions_study.py -- "$role" > work/${role}_final_expression.log 2>&1
python3 src/render_expressions.py "$role"
cp output/$role/${role}_expression_study.blend output/$role/${role}_studio_review.blend
blender -b output/$role/${role}_studio_review.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/verify_contact_actions.py -- "$role" > work/${role}_final_integrated_action.log 2>&1
blender -b output/$role/${role}_studio_review.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/verify_integrated.py -- "$role" > work/${role}_final_integrated_readback.log 2>&1
blender -b output/$role/${role}_studio_review.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/verify_fingers.py -- "$role" > work/${role}_final_finger_contacts.log 2>&1
python3 src/three_viewer.py "$role"
node src/test_three_cpu.mjs "$role"
printf '%s FINAL_PIPELINE_TESTED_NOT_VISUALLY_APPROVED\n' "$role"
