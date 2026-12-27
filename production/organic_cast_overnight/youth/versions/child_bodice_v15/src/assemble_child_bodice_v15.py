import numpy as np,json,hashlib,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];o=root/'output'/'child';prev=root.parent/'cast_quality_belt_ring_repair'/'output'/'child';d=root/'delivery';views=d/'native_cel_child_final';face=d/'native_cel_child_face_final'
def rd(path):return json.loads(path.read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
r=rd(o/'native.json');m={k:v for k,v in r.items()if k not in ('polygons','cloth_anchors')};m['cloth_anchor_counts']={k:len(v['points']) for k,v in r['cloth_anchors'].items()};(o/'native_manifest.json').write_text(json.dumps(m,indent=2))
A=np.load(prev/'geometry.npz');B=np.load(o/'geometry.npz');changed=[]
for name,st,l,*_ in r['sections']:
 p=A['p'][st:st+l];q=B['p'][st:st+l];delta=np.linalg.norm(p-q,axis=1);colors=np.any(A['c'][st:st+l]!=B['c'][st:st+l],axis=1)
 if np.any(delta>1e-6) or np.any(colors):
  mask=delta>1e-6;changed.append({'section':name,'positions_changed':int(mask.sum()),'vertex_colors_changed':int(colors.sum()),'max_mm':float(delta.max()*1000),'source_bounds_changed': [p[mask].min(0).tolist(),p[mask].max(0).tolist()]})
assert len(changed)==3 and np.array_equal(A['tri'],B['tri'])
assert changed[0]['positions_changed']==413 and changed[1]['positions_changed']==472
f=rd(o/'finger_contact_qa.json');a=rd(o/'contact_action_readback.json');b=rd(o/'belt_layer_audit.json');t=rd(o/'outer_tunic_leg_audit.json');n=rd(o/'native_qa.json');exp=rd(o/'expression_qa.json');re=rd(o/'source_reproduction_qa.json')
assert all(v==0 for k,v in f.items() if k in ['native_neutral_belt_layer_pairs','native_neutral_outer_tunic_layer_pairs','native_neutral_upper_drape_layer_pairs','native_neutral_skin_self_triangle_pairs','native_neutral_body_clothing_triangle_pairs','native_neutral_principal_cloth_self_triangle_pairs'])
assert n['remaining_body_contact_pairs']==n['remaining_body_cloth_triangle_pairs']==0 and all(x['pass']for x in a) and len(a)==3 and all(x['pass']for x in f['targets']) and len(f['targets'])==2 and b['pass'] and t['pass'] and re['pass']
assert rd(o/'ovm_skin.json')['verdict']==rd(o/'ovm_principal_cloth.json')['verdict']=='pass' and rd(o/'integrated_readback.json')['passed'] and rd(o/'three_viewer_qa.json')['three_cpu_runtime']['pass'] and rd(o/'waist_tuck_clearance_qa.json')['pass']
assert rd(o/'natural_v14_acceptance.json')['all_measured_pass']
source_sha=sha(o/'child_studio_review.blend');C=rd(views/'child_native_cel_qa.json');F=rd(face/'child_native_cel_qa.json')
assert C['source_sha256']==F['source_sha256']==source_sha and C['source_preserved'] and F['source_preserved'] and len(C['rendered'])==3 and len(F['rendered'])==1
for record,base in [(C,views),(F,face)]:
 for x in record['rendered']:assert sha(base/x['path'])==x['sha256']
report={'role':'child','version':'child_bodice_v15','source_native_sha256':source_sha,'source_geometry_sha256':r['geometrySHA'],'visual_status':'Actual front/three-quarter/profile body inspection: corrected relaxed woven front without visible prior localized raised circular shapes; visual approval remains pending.','before_source':'V14 measured child, preserved unchanged; previous experiments V1-V5 rejected','root_cause':'Inherited dense local torso topology and pointwise cloth following created unnatural localized garment contours; not renderer or camera issue.','source_correction':'Bounded harmonic redistribution and smooth age-appropriate torso area, modest loose woven garment; only these three actual mesh sections changed. Face, hair, limbs, body height, skirt/belt/hem, entire triangle topology and all other position/color sections exact.','changed':changed,'same_triangle_indices':True,'all_other_sections_position_color_exact':True,'actual_neutral_scope_zero':True,'arm_endpoint_pass':3,'finger_target_pass':2,'expression_readback_pass':len(exp['tests']),'belt_state_pass':len(b['results']),'outer_tunic_state_pass':len(t['results']),'strict_skin_topology_pass':True,'principal_cloth_topology_pass':True,'raw_source_reproduction_exact':True,'three_cpu_pass':True,'native_direct_render_count':4,'visual_approval':False,'limitations':'No arbitrary full motion, objects, full Telugu lip sync, character interactions or WebGL browser claim. Hidden lower-tuck unclassified contact records retained; scoped tests only.'}
(o/'child_bodice_v15_recovery_qa.json').write_text(json.dumps(report,indent=2))
(d/'ARKIES_Child_V15_Bodice_Recovery_QA.json').write_text(json.dumps(report,indent=2))
# Actual old and new identical angle plus full explicit other angles.
old=root.parent/'cast_quality_belt_ring_repair'/'delivery'/'native_cel_v14'/'child_body_3quarter.png'
canvas=Image.new('RGB',(1440,840),'#182630');dr=ImageDraw.Draw(canvas)
large=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
dr.text((18,16),'ARKIES | Child — actual native source correction',font=large,fill='white')
dr.text((18,55),'Same 3/4 camera comparison plus front/profile. Real native cloth and topology. Review candidate.',font=small,fill='#dfc7a5')
for i,(path,label) in enumerate([(old,'V14 / BEFORE'),(views/'child_body_3quarter.png','V15 / SAME CAMERA'),(views/'child_body_front.png','V15 / FRONT'),(views/'child_body_profile.png','V15 / PROFILE')]):
 im=Image.open(path).convert('RGB');im.thumbnail((350,700));canvas.paste(im,(i*360+(360-im.width)//2,90));dr.text((i*360+15,800),label,font=small,fill='white')
canvas.save(d/'ARKIES_Child_V15_Actual_Before_After_Views.jpg',quality=94)
files=['child_studio_review.blend','four_view.jpg','expression_views.jpg','native_manifest.json','native_qa.json','ovm_skin.json','ovm_principal_cloth.json','contact_solver.json','contact_action_readback.json','expression_qa.json','integrated_readback.json','finger_contact_qa.json','three_viewer_qa.json','layer_interface_audit.json','belt_layer_audit.json','outer_tunic_leg_audit.json','waist_tuck_clearance_qa.json','source_reproduction_qa.json','child_bodice_v15_recovery_qa.json']
kit=d/'ARKIES_Child_V15_Native_Review_Kit.zip'
with zipfile.ZipFile(kit,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for fn in files:z.write(o/fn,fn)
assert kit.stat().st_size<5*1024*1024
with zipfile.ZipFile(kit)as z:assert z.testzip()is None
print(report)
