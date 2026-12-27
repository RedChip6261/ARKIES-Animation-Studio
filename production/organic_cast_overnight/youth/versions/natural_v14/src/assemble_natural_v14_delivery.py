"""Assemble actual selected native source V14 review assets. Source .blend,
mesh audit results and exact direct Blender portraits must all match. This
does not certify production approval or arbitrary animation readiness."""
from organic_cast import *
import zipfile,hashlib
from PIL import ImageDraw,ImageFont
from pathlib import Path
d=ROOT/'delivery';d.mkdir(exist_ok=True)
roles=['karthik','karthik_follower','student','competitor','boy','child','traveller','villager','attendant','messenger']
# Selection file is internal build routing only; never published as private
# absolute paths. User manifest uses only repository-relative source paths.
sel=json.load(open(ROOT/'work'/'selected_exact_sources.json'))
celmap=json.load(open(ROOT/'work'/'selected_cel_sources.json'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(o,f):return json.load(open(o/(f+'.json')))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28)
sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
records=[];native_files=[];manifest=[]
for role in roles:
 o=OUT/role;R=rd(o,'native');N=rd(o,'native_qa');a=rd(o,'contact_action_readback');f=rd(o,'finger_contact_qa');e=rd(o,'expression_qa');I=rd(o,'integrated_readback');B=rd(o,'belt_layer_audit');T=rd(o,'outer_tunic_leg_audit');W=rd(o,'waist_tuck_clearance_qa');C=rd(o,'source_reproduction_qa');O=rd(o,'ovm_skin');G=rd(o,'ovm_principal_cloth');three=rd(o,'three_viewer_qa');L=rd(o,'layer_interface_audit')
 p=o/(role+'_studio_review.blend');native_sha=sha(p)
 assert native_sha==sel[role]['native_file_sha256'] and R['geometrySHA']==sel[role]['raw_geometry_sha256']
 packet=np.load(o/'native_eval.npz');assert hashlib.sha256(packet['p'].tobytes()+packet['tri'].tobytes()).hexdigest()==N['native_eval_SHA']
 raw=np.load(o/'geometry.npz');assert hashlib.sha256(raw['p'].tobytes()+raw['tri'].tobytes()).hexdigest()==R['geometrySHA']
 assert C['pass'] and O['verdict']=='pass' and G['verdict']=='pass' and N['remaining_body_contact_pairs']==0 and N['remaining_body_cloth_triangle_pairs']==0
 neutral_fields=['native_neutral_skin_self_triangle_pairs','native_neutral_body_clothing_triangle_pairs','native_neutral_principal_cloth_self_triangle_pairs','native_neutral_upper_drape_layer_pairs','native_neutral_belt_layer_pairs','native_neutral_outer_tunic_layer_pairs']
 assert sum(f[k]for k in neutral_fields)==0
 assert len(a)==3 and all(x['pass']for x in a) and len(f['targets'])==2 and all(x['pass']for x in f['targets'])
 assert len(e['tests'])==4 and all(x['pass']for x in e['tests']) and I['passed'] and len(B['results'])==len(T['results'])==4 and B['pass'] and T['pass'] and W['pass'] and three['three_cpu_runtime']['pass']
 assert sha(o/(role+'_360.html'))==three['sha256']
 rec={'role':role,'label':R['design']['label'],'height_m':R['design']['height'],'source_geometry_sha256':R['geometrySHA'],'native_asset_sha256':native_sha,'native_vertices':R['counts']['vertices'],'native_quads':R['counts']['quads'],'source_reproduction_exact':True,'strict_skin_ovm':True,'principal_cloth_ovm':True,'actual_neutral_exact_contact_gates_zero':True,'actual_corrected_arm_endpoints_pass':len(a),'actual_finger_targets_pass':len(f['targets']),'actual_expression_readbacks_pass':len(e['tests']),'actual_belt_layer_states_pass':len(B['results']),'actual_outer_tunic_layer_states_pass':len(T['results']),'actual_leg_below_belt_mm':W['actual_leg_below_belt_mm'],'actual_outer_tunic_below_belt_mm':W['actual_outer_tunic_below_belt_mm'],'raw_inter_garment_layer_pairs':L['overlap_pair_total'],'actual_three_cpu':True,'webgl_browser':'UNVERIFIED','visual_review':'review candidate only, user approval pending'}
 extras=['natural_v14_acceptance.json'] if role!='karthik' else []
 if role in ['traveller','messenger','karthik_follower','villager']:
  x=rd(o,'drape_layer_fit_qa');z=rd(o,'drape_surface_self_audit')
  assert sum(x['after'].values())==0 and len(z['results'])==4 and all(k['nonadjacent_self_triangle_pairs']==0 for k in z['results'])
  rec.update({'upper_drape_pairs_before':sum(x['before'].values()),'upper_drape_pairs_after':0,'raw_drape_layer_pairs_after':sum(x['raw_after'].values()),'drape_core_self_states_pass':len(z['results'])})
  extras+=['drape_layer_fit_qa.json','drape_surface_self_audit.json']
 if (o/'tunic_leg_fit_qa.json').exists():
  q=rd(o,'tunic_leg_fit_qa');assert q['after']==0;rec['outer_coat_local_fit_before']=q['before'];rec['outer_coat_local_fit_after']=0;extras+=['tunic_leg_fit_qa.json']
 if (o/'child_bodice_fairing_qa.json').exists():
  q=rd(o,'child_bodice_fairing_qa');rec['child_bodice_fairing']=q;extras+=['child_bodice_fairing_qa.json']
 if role=='karthik':
  x=rd(o,'motion_triangle_reaudit');y=rd(o,'motion_extra_layer_audit');assert x['pass_frames']==x['total_frames']==75 and y['pass_frames']==y['total_frames']==75
  rec['actual_native_motion_frames_exact']=75;rec['actual_motion_extra_layer_frames_exact']=75
  extras+=['native_motion_diagnostic.mp4','motion_frame_contacts.json','motion_triangle_reaudit.json','motion_extra_layer_audit.json','motion_video_qa.json']
 cd=Path(celmap[role]);CP=rd(cd,role+'_native_cel_qa');assert CP['source_sha256']==native_sha and CP['source_preserved'] and len(CP['rendered'])==2
 for v in CP['rendered']:
  p0=cd/v['path'];assert sha(p0)==v['sha256'];native_files.append((role+'/'+v['path'],p0))
 native_files.append((role+'/'+role+'_native_cel_qa.json',cd/(role+'_native_cel_qa.json')))
 rec['native_cel_actual_portraits']=2
 version='royal_waist_v14'if role=='karthik'else'natural_v14'
 manifest.append({'role':role,'candidate_version':version,'source_root':'versions/'+version+'/src','asset_root':'versions/'+version+'/assets/'+role,'native_asset_sha256':native_sha,'raw_geometry_sha256':R['geometrySHA'],'visual_approval':False})
 # Actual editable native mobile review kit, no duplicate huge raw packet.
 files=[role+'_studio_review.blend','four_view.jpg','expression_views.jpg','native_manifest.json','native_qa.json','ovm_skin.json','ovm_principal_cloth.json','contact_solver.json','contact_action_readback.json','expression_qa.json','integrated_readback.json','finger_contact_qa.json','three_viewer_qa.json','layer_interface_audit.json','belt_layer_audit.json','outer_tunic_leg_audit.json','waist_tuck_clearance_qa.json','source_reproduction_qa.json']+extras
 kit=d/('ARKIES_'+role.title()+'_V14_Native_Review_Kit.zip')
 def makekit(sheets):
  with zipfile.ZipFile(kit,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   for fn in files:
    if sheets or fn not in ['four_view.jpg','expression_views.jpg']:z.write(o/fn,fn)
   z.writestr('README.txt','Actual independently validated native V14 asset, pending artistic approval. Real editable rig and geometry; see explicit scope in QA. No arbitrary-motion, hand-object, full garment simulation or Telugu lip-sync certification. Renderer source and per-role versions on Git.')
 makekit(True)
 if kit.stat().st_size>=5*1024*1024:makekit(False)
 assert kit.stat().st_size<5*1024*1024
 with zipfile.ZipFile(kit)as z:assert z.testzip()is None
 rec['mobile_native_kit_bytes']=kit.stat().st_size;records.append(rec)
# Same real size C++ camera from actual selected native evaluated geometry.
maxh=max(float(np.load(OUT/r/'native_eval.npz')['p'][:,2].max())for r in roles)
canvas=Image.new('RGB',(1750,1438),'#1b2630');dr=ImageDraw.Draw(canvas)
dr.text((20,16),'ARKIES | V14 actual distinct native cast — same-scale C++',font=font,fill='white')
dr.text((20,53),'Actual selected evaluated Blender geometry; exact relative heights. Visual approval pending.',font=sm,fill='#dfc7a5')
for i,r in enumerate(roles):
 o=OUT/r;R=rd(o,'native');n=np.load(o/'native_eval.npz');M=Mesh();M.p=n['p'];M.t=n['tri'];M.c=n['c'];x=i%5*350;y=90+i//5*674
 ctr=[0,float((M.p[:,1].min()+M.p[:,1].max())/2),maxh*.5]
 canvas.paste(view(M,0,target=ctr,h=maxh*1.14,w=350,H=640,dist=4,p=M.p),(x,y));dr.text((x+8,y+643),r.replace('_',' ').title()+f" / {R['design']['height']:.2f}m",font=sm,fill='white')
canvas.save(d/'ARKIES_Youth_V14_Same_Scale_Native_Lineup.jpg',quality=93)
# Actual direct native body/face portraits, same lighting recipe per view.
for viewname,hh,label in [('body_3quarter',1230,'Body'),('face_front',1160,'Face')]:
 can=Image.new('RGB',(1540,hh),'#182630');dr=ImageDraw.Draw(can)
 dr.text((20,16),'ARKIES | V14 actual native Blender cel '+label.lower()+' review',font=font,fill='white')
 dr.text((20,51),'Actual source geometry and CPU-renderer stage. Independent actor framing. User approval pending.',font=sm,fill='#dfc7a5')
 step=570 if label=='Body'else 530;imh=530 if label=='Body'else 490
 for i,r in enumerate(roles):
  im=Image.open(Path(celmap[r])/(r+'_'+viewname+'.png')).convert('RGB');im.thumbnail((305,imh))
  x=i%5*308;y=90+i//5*step;can.paste(im,(x+(308-im.width)//2,y));dr.text((x+8,y+imh+6),r.replace('_',' ').title(),font=sm,fill='white')
 can.save(d/('ARKIES_Youth_V14_Actual_Native_Cel_'+label+'_Portraits.jpg'),quality=93)
# Actual C++ before/after wardrobe style at same independent character age/scale.
prev=Path(os.environ['CAST_REVIEW_BASELINE_ROOT']);can=Image.new('RGB',(1750,680),'#182630');dr=ImageDraw.Draw(can)
dr.text((20,16),'ARKIES | actual prior versus V14 garment/identity source',font=font,fill='white')
dr.text((20,52),'Identical C++ source camera framing by role; no render enhancement or pasted face replacement.',font=sm,fill='#dfc7a5')
for i,r in enumerate(roles):
 x=i%5*350;y=85+i//5*285
 for j,base in enumerate([prev,OUT]):
  im=Image.open(base/r/'four_view.jpg').crop((0,95,520,855));im.thumbnail((170,245));can.paste(im,(x+j*175+3,y));dr.text((x+j*175+7,y+250),r.replace('_',' ').title()+(' / BEFORE' if j==0 else ' / AFTER'),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13),fill='white')
can.save(d/'ARKIES_Youth_V14_Source_Before_After.jpg',quality=92)
# Four native portrait and four C++ individual review packs (each <5MiB).
for start in range(0,10,3):
 subset=roles[start:start+3]
 for kind in ['Native_Cel','CXX_Sheets']:
  part=d/f'ARKIES_Youth_V14_{kind}_Part{start//3+1}.zip'
  with zipfile.ZipFile(part,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   if kind=='Native_Cel':
    for name,p in native_files:
     if name.split('/')[0]in subset:z.write(p,name)
   else:
    for r in subset:
     for fn in ['four_view.jpg','face_views.jpg','hand_views.jpg','expression_views.jpg','contact_actions.jpg']:z.write(OUT/r/fn,r+'/'+fn)
   z.writestr('README.txt','Actual independent character source review images. Not final user approval.')
  if part.stat().st_size>=5*1024*1024 and kind=='CXX_Sheets':
   with zipfile.ZipFile(part,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
    for r in subset:
     for fn in ['four_view.jpg','face_views.jpg','hand_views.jpg','expression_views.jpg']:z.write(OUT/r/fn,r+'/'+fn)
  assert part.stat().st_size<5*1024*1024
  with zipfile.ZipFile(part)as z:assert z.testzip()is None
counts={'actual_native_assets':len(records),'source_reproduction_exact':sum(x['source_reproduction_exact']for x in records),'strict_skin_ovm_pass':sum(x['strict_skin_ovm']for x in records),'principal_cloth_ovm_pass':sum(x['principal_cloth_ovm']for x in records),'actual_neutral_contact_scope_zero':sum(x['actual_neutral_exact_contact_gates_zero']for x in records),'actual_arm_endpoint_pass':sum(x['actual_corrected_arm_endpoints_pass']for x in records),'actual_finger_target_pass':sum(x['actual_finger_targets_pass']for x in records),'actual_expression_readback_pass':sum(x['actual_expression_readbacks_pass']for x in records),'actual_belt_layer_state_pass':sum(x['actual_belt_layer_states_pass']for x in records),'actual_outer_tunic_layer_state_pass':sum(x['actual_outer_tunic_layer_states_pass']for x in records),'actual_drape_core_self_state_pass':sum(x.get('drape_core_self_states_pass',0)for x in records),'actual_native_cel_portrait_count':sum(x['native_cel_actual_portraits']for x in records),'actual_three_cpu_pass':sum(x['actual_three_cpu']for x in records),'karthik_actual_motion_exact_frames':75,'karthik_actual_extra_layer_motion_frames':75,'user_approved_new_designs':0}
(d/'ARKIES_Youth_V14_Final_Measured_QA.json').write_text(json.dumps({'scope':'Ten selected distinct review-only native character candidates. Zero counts verified only for specified actual states and surfaces. All raw waist/seam layer contacts retained; no character-to-character, object grip, arbitrary locomotion, full Telugu viseme/speech or browser WebGL / publication approval claim.','counts':counts,'roles':records},indent=2))
(d/'role_source_versions.json').write_text(json.dumps({'candidate_approval':False,'locked_original_krishna_glb_blob':'d22691603b67d821eef552411b666459cd30a14e','locked_krishna_sheet_blob':'a54375fc1795c7ca4c7c6943010593c8fb29c309','locked_shiva_sheet_blob':'96499e0eff43059644d5b42403e59ddf28b3f7f6','roles':manifest},indent=2))
print(json.dumps(counts,indent=2))
