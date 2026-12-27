#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
r=karthik; o=output/$r; ovm=tools/ovm_review/check_quad_mesh.py
python3 src/organic_cast.py "$r"
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P src/build_native.py -- "$r"
python3 src/render_native.py "$r"
blender -b "$o/${r}_candidate.blend" --disable-autoexec -t 2 -P "$ovm" -- --object 'Anatomy • integrated CC0 body and original head' --strict-closed --require-pass --out "$o/ovm_skin.json" --force
blender -b "$o/${r}_candidate.blend" --disable-autoexec -t 2 -P "$ovm" -- --object 'Wardrobe • physically separated leg fabric' --object 'Wardrobe • smoothly tailored collar and sleeves' --object 'Wardrobe • flared continuous woven tunic' --require-pass --out "$o/ovm_principal_cloth.json" --force
blender -b "$o/${r}_candidate.blend" --disable-autoexec -t 2 --python-exit-code 1 -P src/solve_contacts.py -- "$r"
blender -b "$o/${r}_contact_study.blend" --disable-autoexec -t 2 --python-exit-code 1 -P src/verify_contact_actions.py -- "$r"
python3 src/render_contact_actions.py "$r"
blender -b "$o/${r}_contact_study.blend" --disable-autoexec -t 2 --python-exit-code 1 -P src/verify_motion.py -- "$r"
python3 -c 'import json;d=json.load(open("output/karthik/motion_frame_contacts.json"));assert len(d)==3 and all(x["pass_frames"]==25 for x in d)'
blender -b "$o/${r}_motion_study.blend" --disable-autoexec -t 2 --python-exit-code 1 -P src/export_motion_frames.py -- "$r"
python3 src/render_motion_frames.py "$r"
blender -b "$o/${r}_motion_study.blend" --disable-autoexec -t 2 --python-exit-code 1 -P src/expressions_study.py -- "$r"
python3 src/render_expressions.py "$r"
cp "$o/${r}_expression_study.blend" "$o/${r}_studio_review.blend"
for script in verify_contact_actions verify_integrated verify_fingers verify_motion_contacts_readback; do blender -b "$o/${r}_studio_review.blend" --disable-autoexec -t 2 --python-exit-code 1 -P "src/$script.py" -- "$r"; done
python3 src/three_viewer.py "$r"; node src/test_three_cpu.mjs "$r"
blender -b --factory-startup --disable-autoexec -t 2 -P src/audit_cloth_layer_interfaces.py -- "$r"
python3 -c 'import json;d=json.load(open("output/karthik/motion_triangle_reaudit.json"));assert d["pass_frames"]==75 and d["total_frames"]==75'
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P src/audit_belt_layer.py -- "$r"
python3 - <<'PY'
import json
p='output/karthik/'
d=json.load(open(p+'belt_layer_audit.json'));f=json.load(open(p+'finger_contact_qa.json'));i=json.load(open(p+'integrated_readback.json'));a=json.load(open(p+'contact_action_readback.json'))
assert d['pass'] and len(d['results'])==4 and len(a)==3 and all(x['pass'] for x in a) and len(f['targets'])==2 and all(x['pass']for x in f['targets'])and i['passed']
print('Karthik V14 exact 75 actual source frames + 4 belt layer states + final integrated native source pass, candidate unapproved')
PY
