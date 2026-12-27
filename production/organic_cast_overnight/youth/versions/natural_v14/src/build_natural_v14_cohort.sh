#!/usr/bin/env bash
# Exact final candidate source with natural role-specific cloth, actual waist
# tuck, small bounded neck smoothing; never overwrite earlier verified files.
set -u
cd "$(dirname "$0")/.."
roles=("$@")
[ "${#roles[@]}" -gt 0 ] || roles=(student traveller messenger karthik_follower villager competitor boy child attendant)
for r in "${roles[@]}"; do
 mkdir -p output/$r
 if [ ! -f output/$r/contact_solver.json ]; then
   case "$r" in traveller|messenger) seed="../cast_quality_road_variants/output/$r/contact_solver.json";;karthik_follower|villager) seed="../cast_quality_layer_experiment/output/$r/contact_solver.json";;student) seed="../cast_quality_wardrobe_variants/output/$r/contact_solver.json";;*) seed="../cast_quality/output/$r/contact_solver.json";;esac
   [ -f "$seed" ] && cp "$seed" output/$r/
 fi
 if src/build_role_review.sh "$r" > work/${r}_natural_v14_final_pipeline.log 2>&1; then
  blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P src/audit_belt_layer.py -- "$r" > work/${r}_natural_v14_final_belt.log 2>&1 || { echo "FAIL belt audit $r"; continue; }
  blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P src/audit_cloth_layer_interfaces.py -- "$r" > work/${r}_natural_v14_final_layers.log 2>&1 || { echo "FAIL principal layer audit $r"; continue; }
  case "$r" in traveller|messenger|karthik_follower|villager) blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P src/audit_drape_surface_self.py -- "$r" > work/${r}_natural_v14_final_drape_self.log 2>&1 || { echo "FAIL drape self audit $r"; continue; };; esac
  python3 - "$r" <<'PY'
import json,sys,os
r=sys.argv[1];p='output/'+r+'/'
def rd(f):return json.load(open(p+f+'.json'))
n=rd('native_qa');a=rd('contact_action_readback');f=rd('finger_contact_qa');i=rd('integrated_readback');ovs=rd('ovm_skin');ovc=rd('ovm_principal_cloth');t=rd('three_viewer_qa');b=rd('belt_layer_audit')
checks={'neutral':n['remaining_body_contact_pairs']==0 and n.get('remaining_body_cloth_triangle_pairs')==0,'arm':len(a)==3 and all(x['pass']for x in a),'finger':len(f['targets'])==2 and all(x['pass']for x in f['targets']),'neutral_exact':f['native_neutral_upper_drape_layer_pairs']==0 and f['native_neutral_skin_self_triangle_pairs']+f['native_neutral_body_clothing_triangle_pairs']+f['native_neutral_principal_cloth_self_triangle_pairs']==0,'readback':i['passed'],'topology':ovs['verdict']=='pass'and ovc['verdict']=='pass','three_cpu':t['three_cpu_runtime']['pass'],'belt_layer':b['pass']}
if os.path.exists(p+'drape_layer_fit_qa.json'):
 d=rd('drape_layer_fit_qa');s=rd('drape_surface_self_audit');checks['upper_layer']=sum(d['after'].values())==0;checks['drape_core_self']=all(x['nonadjacent_self_triangle_pairs']==0 for x in s['results'])
print(r,checks,flush=True);open(p+'natural_v14_acceptance.json','w').write(json.dumps({'role':r,'checks':checks,'all_measured_pass':all(checks.values()),'visual_approval':False},indent=2))
PY
 else echo "FAILED source pipeline $r; preserve prior verified candidate pending repair"; fi
done
