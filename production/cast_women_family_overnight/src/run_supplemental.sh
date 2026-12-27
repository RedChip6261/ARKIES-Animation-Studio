#!/usr/bin/env bash
# Wait for actual native baseline completion; process remaining measured defects
# and actual linked expression targets sequentially, with source backups.
set -u
B=(blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1)
for role in "$@"; do
 while ! grep -q "END:$role " work/final_cohort_recovery.log; do sleep 25; done
 echo "SUPPLEMENTAL START:$role $(date -Is)"
 mkdir -p "output/${role}_pre_supplemental"; cp "output/$role/geometry.npz" "output/$role/native.json" "output/$role/four_view.jpg" "output/$role/face_views.jpg" "output/$role/full_static_QA.json" "output/${role}_pre_supplemental/"
 old=$(python -c "import json;print(json.load(open('output/$role/native.json'))['geometrySHA'])")
 # Body/garment raw intersections are audited against actual source objects, not guessed.
 if python -c "import json;r=json.load(open('output/$role/full_static_QA.json'));assert any('bangles' in k and k.startswith('Anatomy') and v>0 for k,v in r['body_and_wardrobe_raw_cross_pairs'].items())" 2>/dev/null; then
  "${B[@]}" --python src/fit_bangles_generic.py -- "$role" >"work/${role}_supplemental_bangle.log" 2>&1 || true
 fi
 if python -c "import json;r=json.load(open('output/$role/full_static_QA.json'));assert any('fitted choli' in k and v>0 for k,v in r['body_and_wardrobe_self_nonadjacent'].items())" 2>/dev/null; then
  "${B[@]}" --python src/repair_choli_underarm.py -- "$role" >"work/${role}_supplemental_choli.log" 2>&1 || true
 fi
 for part in 'fitted choli' 'modest lower leg cotton' 'continuous axial quad skirt'; do
  if python -c "import json;r=json.load(open('output/$role/full_static_QA.json'));assert any('$part' in k and k.startswith('Anatomy') and v>0 for k,v in r['body_and_wardrobe_raw_cross_pairs'].items())" 2>/dev/null; then
   "${B[@]}" --python src/repair_cross_generic.py -- "$role" "$part" 'integrated CC0' >"work/${role}_supplemental_${part// /_}_cross.log" 2>&1 || true
  fi
 done
 if python -c "import json;r=json.load(open('output/$role/full_static_QA.json'));assert any('fitted waist edging' in k and 'continuous axial quad skirt' in k and v>0 for k,v in r['body_and_wardrobe_raw_cross_pairs'].items())" 2>/dev/null; then
  "${B[@]}" --python src/repair_cross_generic.py -- "$role" 'fitted waist edging' 'continuous axial quad skirt' >"work/${role}_supplemental_belt_cross.log" 2>&1 || true
 fi
 # Reaudit before deciding whether the pallu must be revisited after other garment changes.
 "${B[@]}" --python src/audit_full_static.py -- "$role" >"work/${role}_supplemental_static1.log" 2>&1 || true
 if grep -q 'continuous shoulder-to-back' "output/$role/native.json"; then
  if python -c "import json;r=json.load(open('output/$role/full_static_QA.json'));assert any('continuous shoulder-to-back' in k and v>0 for k,v in r['body_and_wardrobe_raw_cross_pairs'].items())" 2>/dev/null; then
   for x in 1 2; do
    "${B[@]}" --python src/repair_drape_local.py -- "$role" >"work/${role}_supplemental_pallu${x}.log" 2>&1 || break
    cp "output/$role/pallu_local_BVH_QA.json" "work/${role}_supplemental_pallu${x}.json"
    if python -c "import json;assert sum(json.load(open('output/$role/pallu_local_BVH_QA.json'))['best'].values())==0" 2>/dev/null;then break;fi
   done
  fi
 fi
 # Other genuinely measured garment self-pairs; keep guarded changes only.
 for part in 'modest lower leg cotton' 'continuous axial quad skirt'; do
  if python -c "import json;r=json.load(open('output/$role/full_static_QA.json'));assert any('$part' in k and v>0 for k,v in r['body_and_wardrobe_self_nonadjacent'].items())" 2>/dev/null;then
   "${B[@]}" --python src/repair_section_self.py -- "$role" "$part" >"work/${role}_supplemental_${part// /_}_self.log" 2>&1 || true
  fi
 done
 "${B[@]}" --python src/audit_full_static.py -- "$role" >"work/${role}_supplemental_static2.log" 2>&1 || true
 new=$(python -c "import json;print(json.load(open('output/$role/native.json'))['geometrySHA'])")
 if [ "$old" != "$new" ]; then
  python src/render_packet.py "$role" >"work/${role}_supplemental_cpp.log" 2>&1 || true
  "${B[@]}" --python src/native_rig.py -- "$role" >"work/${role}_supplemental_native.log" 2>&1 || { echo "SUPPLEMENTAL RIG FAIL:$role"; continue; }
  python src/export_glb.py "$role" >"work/${role}_supplemental_glb.log" 2>&1 && node src/validate_three.mjs "output/$role/$role.glb" >"output/$role/three_buffer_QA.json" || true
 fi
 python src/expression_targets.py "$role" >"work/${role}_expression.log" 2>&1 && "${B[@]}" --python src/native_faces.py -- "$role" >"work/${role}_native_faces.log" 2>&1 || true
 echo "SUPPLEMENTAL END:$role $(date -Is)"
done
