"""Assemble actual native-source review artifacts. Every pass count is derived
from persisted independent checks, not output existence; no new character
approval is implied. Run after all ten final reviewed native assets exist."""
from organic_cast import *
from PIL import ImageDraw,ImageFont
import zipfile,hashlib,shutil
roles=['karthik','karthik_follower','student','competitor','boy','child','traveller','villager','attendant','messenger']
d=ROOT/'delivery';d.mkdir(exist_ok=True)
fnt='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';reg='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
title=ImageFont.truetype(fnt,28);small=ImageFont.truetype(reg,17)
records=[]
for role in roles:
 o=OUT/role;R=json.load(open(o/'native.json'));nat=json.load(open(o/'native_qa.json'));ovm=json.load(open(o/'ovm_skin.json'));clothovm=json.load(open(o/'ovm_principal_cloth.json'));contact=json.load(open(o/'contact_solver.json'));readback=json.load(open(o/'contact_action_readback.json'));ex=json.load(open(o/'expression_qa.json'));ir=json.load(open(o/'integrated_readback.json'));finger=json.load(open(o/'finger_contact_qa.json'));three=json.load(open(o/'three_viewer_qa.json'));p=o/(role+'_studio_review.blend')
 if not p.exists():raise RuntimeError('missing integrated actual file '+role)
 # Do not accidentally package a prior version's successful tests after source
 # regeneration or a failed later pipeline. Match actual source/evaluated bytes.
 source_time=(o/'native.json').stat().st_mtime_ns
 for name in ['four_view.jpg','face_views.jpg','hand_views.jpg','native_qa.json','ovm_skin.json','ovm_principal_cloth.json','contact_solver.json','expression_qa.json','integrated_readback.json','finger_contact_qa.json','three_viewer_qa.json']:
  assert (o/name).stat().st_mtime_ns>=source_time,(role,'stale',name)
 for name in ['integrated_readback.json','finger_contact_qa.json','contact_action_readback.json','three_viewer_qa.json']:
  assert (o/name).stat().st_mtime_ns>=p.stat().st_mtime_ns,(role,'not reopened latest native',name)
 z=np.load(o/'geometry.npz');assert hashlib.sha256(z['p'].tobytes()+z['tri'].tobytes()).hexdigest()==R['geometrySHA'],(role,'raw geometry mismatch')
 z=np.load(o/'native_eval.npz');assert hashlib.sha256(z['p'].tobytes()+z['tri'].tobytes()).hexdigest()==nat['native_eval_SHA'],(role,'evaluated geometry mismatch')
 assert hashlib.sha256((o/(role+'_360.html')).read_bytes()).hexdigest()==three['sha256'],(role,'viewer mismatch')
 rec={'role':role,'label':R['design']['label'],'source_design':R['design'],'native_vertex_count':R['counts']['vertices'],'native_quads':R['counts']['quads'],'body_connected_components':nat['body_connected_components'],'body_boundary_edges':nat['body_boundary_edges'],'body_nonmanifold_edges':nat['body_nonmanifold_edges'],'bone_count':nat['bone_count'],'finger_bones':nat['finger_bones'],'neutral_skin_clothing_polygon_pairs':nat['remaining_body_contact_pairs'],'neutral_exact_skin_self_triangle_pairs':finger['native_neutral_skin_self_triangle_pairs'],'neutral_exact_body_cloth_triangle_pairs':finger['native_neutral_body_clothing_triangle_pairs'],'neutral_exact_principal_cloth_self_triangle_pairs':finger['native_neutral_principal_cloth_self_triangle_pairs'],'ovm_verdict':ovm['verdict'],'ovm_cage_counts':ovm['objects'][0]['cage']['counts'],'ovm_principal_cloth_verdict':clothovm['verdict'],'ovm_principal_cloth_counts':{x['object']:x['cage']['counts']for x in clothovm['objects']},'actual_finger_target_self_contact_pass':sum(x['pass']for x in finger['targets']),'actual_finger_target_self_contact_total':len(finger['targets']),'raw_body_clothing_pose_tests_pass':sum(sum(t['body_clothing_contacts'].values())==0 for t in nat['pose_tests']),'raw_body_clothing_pose_tests_total':len(nat['pose_tests']),'corrected_arm_targets_pass':sum(t['pass']for t in contact['tests']),'corrected_arm_targets_total':len(contact['tests']),'reopened_corrected_arm_targets_pass':sum(t['pass']for t in readback),'reopened_corrected_arm_targets_total':len(readback),'expression_tests_pass':sum(t['pass']for t in ex['tests']),'expression_tests_total':len(ex['tests']),'integrated_readback_pass':ir['passed'],'three_cpu_runtime_pass':three.get('three_cpu_runtime',{}).get('pass',False),'webgl_browser_runtime':'UNVERIFIED','visual_status':'review candidate, not user-approved','native_asset_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_geometry_SHA':R['geometrySHA']}
 layer=json.load(open(o/'layer_interface_audit.json'))
 rec['neutral_principal_inter_garment_raw_triangle_pairs']=layer['overlap_pair_total']
 rec['inter_garment_pair_scope']='Unclassified actual overlaps between separate clothing layers, including intentionally tucked waist seams; shoulder layers require further visual/contact repair. Not zero layer clipping.'
 if role=='karthik':
  rec['native_motion_frames_verified']=sum(x['pass_frames'] for x in json.load(open(o/'motion_frame_contacts.json')))
  rec['native_motion_frames_exact_triangle_reaudit']=json.load(open(o/'motion_triangle_reaudit.json'))['pass_frames']
 records.append(rec)
 R.pop('polygons');R['cloth_anchor_counts']={k:len(v['points'])for k,v in R.pop('cloth_anchors',{}).items()};(o/'native_manifest.json').write_text(json.dumps(R,indent=2))
 # Per-identity mobile-sized native kit; full-resolution detail sheets on repo.
 files=[role+'_studio_review.blend','four_view.jpg','expression_views.jpg','native_manifest.json','native_qa.json','ovm_skin.json','ovm_principal_cloth.json','contact_solver.json','contact_action_readback.json','expression_qa.json','integrated_readback.json','finger_contact_qa.json','three_viewer_qa.json','layer_interface_audit.json']
 if role=='karthik':files+=['native_motion_diagnostic.mp4','motion_frame_contacts.json','motion_triangle_reaudit.json','motion_video_qa.json','source_reproduction_qa.json','native_blender_four_view.jpg','native_blender_render_qa.json']
 f=d/('ARKIES_'+role.title().replace('_','_')+'_Native_Review_Kit.zip')
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for fn in files:z.write(o/fn,fn)
  z.writestr('README.txt',f'''{R['design']['label']} | independent native review candidate, not approved for final animation.
Actual native model preserves editable human anatomy, rig, measured contact-safe action targets, closed-mouth expression studies. Review actual C++ and Blender sheets; WebGL browser playback not tested. No paid APIs. Source, license and reproducible engine scripts in GitHub branch. Canonical unnamed role ages are explicitly proposals. Full cloth collision, hand-object contact, locomotion, and Telugu lip-sync remain unverified.
''')
 with zipfile.ZipFile(f)as z:assert z.testzip() is None
 if f.stat().st_size>=5*1024*1024:
  # Native geometry and proof remain; split the review image to a separate file.
  with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
   for fn in files:
    if fn not in ('four_view.jpg','expression_views.jpg','native_blender_four_view.jpg'):z.write(o/fn,fn)
   z.writestr('README.txt','Independent native review candidate, not user-approved. Review sheets separated for mobile 5MiB limit.')
 rec['mobile_kit_bytes']=f.stat().st_size;assert rec['mobile_kit_bytes']<5*1024*1024
 # Deliver separate full individual sheets with unique canonical file names.
 for name in ['four_view.jpg','face_views.jpg','hand_views.jpg','expression_views.jpg']:
  shutil.copyfile(o/name,d/('ARKIES_'+role+'_'+name))
# Actual same-scale lineup, no resizing models to resemble each other.
maxh=max(float(np.load(OUT/r/'native_eval.npz')['p'][:,2].max())for r in roles);h=maxh*1.14
cw,ch=350,640;canvas=Image.new('RGB',(5*cw,2*(ch+34)+90),'#1b2630');dr=ImageDraw.Draw(canvas)
dr.text((20,17),'ARKIES | ten distinct actual native cast candidates',font=title,fill='white')
dr.text((20,53),'Same C++ camera, measured real size, original evaluated Blender geometry; none production approved',font=small,fill='#D8C4A9')
for i,role in enumerate(roles):
 o=OUT/role;q=np.load(o/'native_eval.npz');R=json.load(open(o/'native.json'));M=Mesh();M.p=q['p'];M.t=q['tri'];M.c=q['c'];x=(i%5)*cw;y=90+(i//5)*(ch+34)
 ctr=[0,float((M.p[:,1].min()+M.p[:,1].max())/2),maxh*.5]
 canvas.paste(view(M,0,target=ctr,h=h,w=cw,H=ch,dist=4,p=M.p),(x,y));dr.text((x+11,y+ch+5),R['design']['label']+' / '+str(round(R['design']['height'],2))+'m',font=small,fill='white')
canvas.save(d/'ARKIES_Youth_Ten_Same_Scale_Native_Lineup.jpg',quality=93)
# Individual actual face review crop (no image generation / no geometry substitution).
face=Image.new('RGB',(5*350,2*455+75),'#1b2630');df=ImageDraw.Draw(face)
df.text((20,17),'ARKIES | native candidate face identity lineup',font=title,fill='white');df.text((20,52),'Individual original sculpted faces • actual C++ close views • pending artistic approval',font=small,fill='#D8C4A9')
for i,role in enumerate(roles):
 q=Image.open(OUT/role/'face_views.jpg');w,hh=q.size;x=(i%5)*350;y=75+(i//5)*455
 face.paste(q.crop((0,85,w//2,hh-12)).resize((350,430)),(x,y));df.text((x+9,y+432),role.replace('_',' ').title(),font=small,fill='white')
face.save(d/'ARKIES_Youth_Ten_Face_Identity_Lineup.jpg',quality=93)
summary={'scope':'Ten assigned individual cast candidates only; no user approval, full animation or all 35-role claim. Actual editable Blender source, distinct native geometry and C++ camera review.','roles':records,'counts':{'native_assets':len(records),'neutral_zero_body_cloth_polygon_pairs':sum(x['neutral_skin_clothing_polygon_pairs']==0 for x in records),'neutral_zero_exact_triangle_all_three_gates':sum(x['neutral_exact_skin_self_triangle_pairs']+x['neutral_exact_body_cloth_triangle_pairs']+x['neutral_exact_principal_cloth_self_triangle_pairs']==0 for x in records),'ovm_strict_closed_pass':sum(x['ovm_verdict']=='pass' for x in records),'ovm_principal_cloth_pass':sum(x['ovm_principal_cloth_verdict']=='pass'for x in records),'corrected_motion_endpoints_pass':sum(x['reopened_corrected_arm_targets_pass'] for x in records),'actual_finger_target_self_contact_pass':sum(x['actual_finger_target_self_contact_pass']for x in records),'actual_finger_target_self_contact_total':sum(x['actual_finger_target_self_contact_total']for x in records),'corrected_motion_endpoints_total':sum(x['corrected_arm_targets_total'] for x in records),'raw_body_clothing_pose_tests_pass':sum(x['raw_body_clothing_pose_tests_pass']for x in records),'raw_body_clothing_pose_tests_total':sum(x['raw_body_clothing_pose_tests_total']for x in records),'expressions_pass':sum(x['expression_tests_pass']for x in records),'expressions_total':sum(x['expression_tests_total']for x in records),'integrated_readback_pass':sum(x['integrated_readback_pass']for x in records),'actual_three_cpu_runtime':sum(x['three_cpu_runtime_pass']for x in records),'webgl_browser_runtime_pass':0,'user_approved_new_designs':0},'known_limits':['Native tests cover neutral skin/cloth contact, principal cloth self-intersections, and limited arm pose probes. Other layered accessories, garment-to-garment overlaps, arbitrary locomotion and all possible movements remain unverified.','Closed-mouth expression studies only, not full Telugu phoneme mapping or lip sync.','Direct Workbench gallery is diagnostic, C++ cel style actual visual preview; Three.js CPU geometry verified but no device/browser WebGL playback.','Artistic style is improved and differentiated; not final approval or perfect visual match.']}
(d/'ARKIES_Youth_Ten_Native_QA.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary['counts'],indent=2))
# Actual same-camera front crop from the preserved source prior visual candidate
# and final corrected native face. Both are real C++ renderer outputs.
cmp=Image.new('RGB',(5*350,4*430+150),'#1b2630');dc=ImageDraw.Draw(cmp)
dc.text((20,17),'ARKIES | native face recovery before / after',font=title,fill='white')
dc.text((20,55),'Preserved prior native shape vs final corrected shape, same frontal angle and close-up framing',font=small,fill='#D8C4A9')
for i,role in enumerate(roles):
 old=(ROOT/'work'/('karthik_V6_verified' if role=='karthik' else role+'_pre_face_recovery')/'face_views.jpg')
 new=OUT/role/'face_views.jpg'
 if not old.exists():raise RuntimeError('missing prior face source proof '+role)
 for state,p in enumerate([old,new]):
  q=Image.open(p);w,hh=q.size;x=(i%5)*350;y=90+((i//5)*2+state)*430
  cmp.paste(q.crop((0,82,w//2,hh-14)).resize((350,402)),(x,y))
  dc.text((x+9,y+404),role.replace('_',' ').title()+(' / BEFORE' if state==0 else ' / AFTER'),font=small,fill='white')
cmp.save(d/'ARKIES_Youth_Face_Recovery_Before_After.jpg',quality=93)
# Explicit scoped defect resolution registry. Evidence refers to saved native
# artifacts and actual render review; broad aesthetic/animation approval pending.
defects=[
 {'id':'WARD-LAYERS-10','scope':'separate principal garment layer interfaces','severity':'major','defect':'Supplemental exact native triangle audit detected unclassified contacts between independent clothing surfaces. Shoulder textile intersections are visible-risk, distinct from the measured skin and same-island cloth gates; waist layers may be deliberately tucked.','source_correction':'Independent shoulder-over-body fitting and isolated inter-layer correction experiments underway; do not automatically exclude seam contacts or certify unrestricted cloth movement.','validation':'per-role layer_interface_audit.json preserves all exact raw intersection counts and bounds','status':'OPEN: blanket zero garment-to-garment clipping NOT demonstrated'}, 
 {'id':'WARD-SELF-09','scope':'principal leg/sleeve/tunic garment surfaces of all ten','severity':'critical','defect':'Independent OVM extended audit found prior internally self-crossed crotch/axilla cloth (Karthik V10 pants 91, shirt 54 same-island pairs despite zero body-to-cloth)','source_correction':'localized physically compressed source cloth allowances using exact original skin anchor mesh points, actual native triangle BVH self checks and topology-neighbour localized corrective shrink; no global collapse or hidden geometry','validation':'independent final principal cloth OVM and native before/after counts; corrected target motion native skin/cloth self/body-contact checks','status':'see per-role independent pass results; no claim about arbitrary layered clothing/prop or full locomotion'},

 {'id':'CAST-NATIVE-01','scope':'ten assigned roles','severity':'critical','defect':'Prior construction blockouts were not human organic models','source_correction':'independent CC0 morph-selected quad skin, original sculpted head/face, connected neck and actual skin topology, 49-bone rig with 30 finger controls','validation':'all final native assets and OVM strict body audits, actual four-view C++ review','status':'verified measured structure; user visual approval pending'},
 {'id':'FACE-02','scope':'nine nonroyal roles','severity':'major','defect':'Pinched triangular cheeks, overly narrow jaw and detached-looking groom curves in prior native reviews','source_correction':'bounded individual cheek/jaw controls and actual face vertical remap, retained identity-specific forehead/hair and age; removed visibly floating fine groom curves','validation':'actual preserved before/after same frontal-angle source renders, native OVM and expression recheck per role','status':'visual improvement confirmed locally; no production approval'},
 {'id':'CHILD-03','scope':'child','severity':'critical','defect':'26 same-island self intersections from mixed age morphology in inner pelvis and lateral little toes','source_correction':'localized anatomical template-side pelvis separation and fitted child-space toe cage correction; age scale/body otherwise preserved','validation':'prior failed OVM report archived; actual corrected native strict closed body OVM report','status':'measured 0 remaining same-island body intersections if final OVM pass'},
 {'id':'WARD-04','scope':'follower/traveller/villager/messenger','severity':'major','defect':'Shoulder and waist fabric floated from earlier body bounding estimate','source_correction':'actual garment-surface triangle ray projection and continuous cloth shoulder bridge; independent role-specific tied shoulder knot, bundle, head wrap and scroll','validation':'actual four-view native-source C++ renders plus body-clothing intersection counts','status':'neutral contact gate scoped only; full cloth self/collision dynamics unverified'},
 {'id':'ROYAL-05','scope':'Karthik','severity':'major','defect':'Floating/oversized signet, shiny detached-looking shoulder plates, face too long and thin','source_correction':'true index-section contour ring with clearance; matte gold panels derived directly from actual tailored cloth topology; ray-projected chest trim; natural jaw/eyes/brows and asymmetrical groom','validation':'zero signet and neutral skin-clothing contacts; hand closeups, direct Blender and C++ four views; exact equal-scale locked Krishna comparison','status':'limited visual/neutral contact gate verified; not artistic approval'},
 {'id':'RIG-06','scope':'ten assigned roles','severity':'critical','defect':'Raw inward upper arm and some forearm motion intersected actual body/clothing','source_correction':'anatomical rest arm spacing and topology-adjacent weight smoothing; physically measured bounded corrective neighboring joint angles with exact primary-angle retention','validation':'raw failures retained in native QA; actual corrected target action contact and independent reopened readback; Karthik 75-frame native motion exact match','status':'scoped action proof only; arbitrary movements and hand-to-prop contact unverified'},
 {'id':'FACE-07','scope':'ten assigned roles','severity':'major','defect':'Only neutral facial shape / preliminary blink, reduced expressive coherence','source_correction':'coordinated native shared skin/face shapes for smile, concern, focus, blink with actual eyelid occlusion and unchanged separate brows','validation':'actual rendered expressions, body self contact, final native packet readback','status':'closed-mouth expressive studies; full Telugu viseme and emotional scene acting unverified'},
 {'id':'VIEW-08','scope':'ten assigned roles','severity':'medium','defect':'Three.js pose-selection button did not immediately redraw character','source_correction':'recompute actual mesh normals and bounding sphere and render on pose selection; embedded offline geometry','validation':'actual embedded vendor Three.js r180 CPU BufferGeometry, Raycaster, pose motion and neutral round trip','status':'CPU runtime verified; WebGL browser and Android interaction unverified (local browser executable absent; official download returned 403)'},
]
(d/'ARKIES_Youth_Defect_Resolution_Registry.json').write_text(json.dumps(defects,indent=2))
# Compact mobile review sheet packs preserve each role separately (no re-encoded
# contact sheet replacing detailed originals).
for start in range(0,len(roles),3):
 part=d/f'ARKIES_Youth_Individual_Review_Sheets_Part{start//3+1}.zip'
 with zipfile.ZipFile(part,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for role in roles[start:start+3]:
   for fn in ['four_view.jpg','face_views.jpg','hand_views.jpg','expression_views.jpg','contact_actions.jpg']:
    p=OUT/role/fn;z.write(p,role+'/'+fn)
  z.writestr('README.txt','Actual native-source C++ character review sheets. Each role independently authored; not final publication approval.')
 with zipfile.ZipFile(part)as z:assert z.testzip() is None
 if part.stat().st_size>=5*1024*1024:
  # Separate contact action diagrams if the mobile package would exceed 5MiB.
  with zipfile.ZipFile(part,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   for role in roles[start:start+3]:
    for fn in ['four_view.jpg','face_views.jpg','hand_views.jpg','expression_views.jpg']:z.write(OUT/role/fn,role+'/'+fn)
 assert part.stat().st_size<5*1024*1024
