#!/usr/bin/env bash
# Read-only independent native body audit on the final exact source-selected
# rig after the linked shape-key proof matches the same source hash.
set -u
for role in "$@"; do
 while ! python -c "import json, pathlib; o=pathlib.Path('output/$role'); r=json.load(open(o/'native.json'));f=json.load(open(o/'native_facial_QA.json')); assert f['base_geometry_sha']==r['geometrySHA'] and (o/'${role}_native.blend').exists()" 2>/dev/null; do sleep 30; done
 echo "FINAL OVM START:$role $(date -Is)"
 obj='Anatomy • integrated CC0 body and original head';flags=(--strict-closed)
 if [ "$role" = 'chinni' ]; then obj='Chinni • continuous organic remeshed and retopologized simian';flags+=(--strict-quads);fi
 blender -b "output/$role/${role}_native.blend" --disable-autoexec -t 1 --python-exit-code 1 --python /tmp/arkies-ovm-review/skills/ovm-review-tech/scripts/check_quad_mesh.py -- --object "$obj" "${flags[@]}" --out "output/$role/ovm_selected_native_QA.json" >"work/${role}_ovm_selected.log" 2>&1 || echo "OVM TOOL FAIL:$role"
 echo "FINAL OVM END:$role $(date -Is)"
done
