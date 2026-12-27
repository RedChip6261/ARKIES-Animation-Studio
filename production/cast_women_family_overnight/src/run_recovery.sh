#!/usr/bin/env bash
# Measured additive candidate recovery: never publishes or marks artistic approved.
set -u
for role in "$@"; do
  echo "START:$role $(date -Is)"
  mkdir -p "output/${role}_pre_native_recovery"
  cp "output/$role/geometry.npz" "output/$role/native.json" "output/$role/four_view.jpg" "output/$role/face_views.jpg" "output/${role}_pre_native_recovery/"
  B=(blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1)
  "${B[@]}" --python src/repair_body_contact.py -- "$role" >"work/${role}_body_recovery.log" 2>&1 || { echo "body FAIL:$role"; continue; }
  if grep -q 'continuous shoulder-to-back' "output/$role/native.json"; then
    for a in 1 2 3; do
      "${B[@]}" --python src/repair_drape_local.py -- "$role" >"work/${role}_local_pass${a}.log" 2>&1 || break
      cp "output/$role/pallu_local_BVH_QA.json" "work/${role}_local_pass${a}.json"
      if python -c "import json;assert sum(json.load(open('output/$role/pallu_local_BVH_QA.json'))['best'].values())==0" 2>/dev/null; then break; fi
    done
    if python -c "import json;assert sum(json.load(open('output/$role/pallu_local_BVH_QA.json'))['best'].values())==0" 2>/dev/null; then
      "${B[@]}" --python src/smooth_pallu_tension.py -- "$role" >"work/${role}_tension.log" 2>&1 || true
    fi
  fi
  "${B[@]}" --python src/audit_full_static.py -- "$role" >"work/${role}_full_static_pre.log" 2>&1 || { echo "audit FAIL:$role"; continue; }
  if python -c "import json; r=json.load(open('output/$role/full_static_QA.json'));assert any('fitted choli' in k and v>0 for k,v in r['body_and_wardrobe_self_nonadjacent'].items())" 2>/dev/null; then
    "${B[@]}" --python src/repair_section_self.py -- "$role" 'fitted choli' >"work/${role}_choli_repair.log" 2>&1 || true
  fi
  "${B[@]}" --python src/audit_full_static.py -- "$role" >"work/${role}_full_static_final.log" 2>&1 || true
  python src/render_packet.py "$role" >"work/${role}_final_cpp.log" 2>&1 || { echo "C++ FAIL:$role"; continue; }
  "${B[@]}" --python src/native_rig.py -- "$role" >"work/${role}_final_native.log" 2>&1 || { echo "native rig FAIL:$role"; continue; }
  blender -b "output/$role/${role}_native.blend" --disable-autoexec -t 1 --python-exit-code 1 --python /tmp/arkies-ovm-review/skills/ovm-review-tech/scripts/check_quad_mesh.py -- --object 'Anatomy • integrated CC0 body and original head' --strict-closed --out "output/$role/ovm_body_final_QA.json" >"work/${role}_final_ovm.log" 2>&1 || true
  python src/export_glb.py "$role" >"work/${role}_glb.log" 2>&1 && node src/validate_three.mjs "output/$role/$role.glb" >"output/$role/three_buffer_QA.json" || true
  echo "END:$role $(date -Is)"
done
