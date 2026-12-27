"""Actual selected turnarounds, source hashes, native checks and evidence matrix.
No automated or user artistic acceptance is inferred from technical checks."""
from pathlib import Path
import json,hashlib,sys,zipfile,math
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R=Path(__file__).resolve().parents[1]; O=R/'output'; D=R/'delivery'; PROOF=R/'proof_final';PROOF.mkdir(exist_ok=True)
roles=['ila','tata','elder','mother','sister','vishakha','healer','family_a','family_b','family_c','family_d','chinni']
def rd(p,name,default=None):
 q=p/name
 return json.load(open(q)) if q.exists() else default
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def val(log,k,default=None):return log.get(k,default)if log else default
notes={
'ila':'Canonical 16-year-old seer; pale blue wrap, silver-thread braid, scroll case and strap. Profile gaze/hair and fabric fold shapes remain simplified.',
'tata':'Canonical E009 elder; stooped outline, white rooted stubble, burn marks, dusty ivory unstitched wrap, faded-blue shawl and tied shoulder bundle. Pose/skin styling needs further polish; limping performance and bell interaction not yet validated.',
'elder':'Broad elder anatomy, silver fringe and beard, layered mountain cloth. Round beard outline and garment hem have simplified styling.',
'mother':'Mature village mother, ochre wrap, dark braid; static continuity corrected, age/concern still softly simplified.',
'sister':'Younger face with pale muted wrap and loose braid. Independent actual linked shapes and hand proof; stiff final A-pose, fabric/hairstyle need artistic polish.',
'vishakha':'Green-black armored tunic, dark veil, snake-scale marks, antidote vial and neck cord; costume is stylized and not fully dynamic.',
'healer':'Independent mature male work tunic, herb shawl, compact tied hair and rooted moustache; garment silhouette still reads similarly to other draped outfits.',
'family_a':'Distinct mature woman, rounded anatomy, olive cotton wrap; background role concept approval pending.',
'family_b':'Distinct broad mature farmer, rooted dark moustache, short modest work wrap; no full-field working movement tested.',
'family_c':'Distinct elder woman silver low bun and plum-violet wrap; still simpler than hero aesthetic.',
'family_d':'Distinct proposed 9–11-year-old child, plain ochre tunic, green native leg sleeves; static clearance proved, leg silhouette modest but quite straight.',
'chinni':'Ember-orange simian cub, crouched anatomy, visible paws and curled tail; actual native facial targets and paw test. Face inserts and closed blink are stylized, not full skeletal/lid IK.'
}
matrix=[]
for role in roles:
 o=O/role; r=rd(o,'native.json'); g=np.load(o/'geometry.npz'); actual=hashlib.sha256(g['p'].astype('f').tobytes()+g['tri'].astype('i').tobytes()).hexdigest();assert actual==r['geometrySHA'],role
 f=rd(o,'full_static_QA.json'); n=rd(o,'native_blender_QA.json');fa=rd(o,'native_facial_QA.json');ex=rd(o,'expression_QA.json');three=rd(o,'three_buffer_QA.json');ov=rd(o,'ovm_selected_native_QA.json');motion=rd(o,'hand_motion_0p22_QA.json');encode=rd(o,'hand_motion_encoding_QA.json');stream=(encode or {}).get('streams',[{}])[0];ovobj=(ov or {}).get('objects',[{}])[0].get('cage',{})
 static_self=sum(f['body_and_wardrobe_self_nonadjacent'].values()) if f else None; static_cross=sum(f['body_and_wardrobe_raw_cross_pairs'].values()) if f else None
 fvalid=f is not None and f['geometry_sha']==actual
 nativeok=n is not None and n['source_vertices']==n['actual_vertices']==len(g['p']) and (o/(role+'_native.blend')).exists()
 facemax=max([x['max_native_delta_error_m']for x in (fa or {}).get('checks',{}).values()],default=None)
 facevalid=bool(fa and ex and fa['base_geometry_sha']==ex['base_geometry_sha']==actual and (o/(role+'_native_expression_rig.blend')).exists() and set(fa['checks'])==set(ex['targets']) and all(abs(fa['checks'][k]['actual_max_movement_m']-v['max_deformation_m'])<1e-6 and fa['checks'][k]['changed_source_vertices']==v['changed_vertices'] for k,v in ex['targets'].items()))
 mp=bool(motion and motion['base_geometry_sha']==actual);vpath=o/'hand_motion_0p22_preview.mp4'
 motionpass=mp and motion['verdict']=='PASS' and len(motion['frames'])==24 and all(x['body_self_nonadjacent']==0 and sum(x['body_wardrobe_cross'].values())==0 for x in motion['frames'])
 encoded=bool(vpath.exists() and int(stream.get('nb_read_frames',stream.get('nb_frames',0)))==24 and float(stream.get('duration',0))==1.0 and stream.get('r_frame_rate',stream.get('avg_frame_rate'))=='24/1')
 m={'role':role,'geometry_sha':actual,'geometry_vertices':len(g['p']),'geometry_native_polygons':len(r['polygons']),'actual_four_view':(o/'four_view.jpg').exists(),'same_source_static':fvalid,'body_wardrobe_raw_self_pairs':static_self,'body_wardrobe_raw_cross_pairs':static_cross,'body_wardrobe_static_gate':bool(fvalid and static_self==0 and static_cross==0),'other_face_hair_insert_contacts_raw':f['other_insert_contacts_raw']if f else None,'native_blender_rig':nativeok,'body_ovm_strict_closed_pass':val(ov,'verdict')=='pass','body_verts':ovobj.get('vertices'),'body_faces':ovobj.get('faces'),'body_quads':ovobj.get('quad'),'native_bones':(n or {}).get('rigging',{}).get('bones'),'native_finger_digit_bones':(n or {}).get('rigging',{}).get('finger_bones'),'native_linked_facial_targets_exact':facevalid,'native_facial_target_max_error_m':facemax,'three_revision':val(three,'three_revision'),'three_actual_glb_finite_buffer':bool(three and str(three['three_revision'])=='180' and three['finite_normals'] and three['vertices']==len(g['p']) and (o/(role+'.glb')).exists()),'three_actual_glb_sha256':sha(o/(role+'.glb'))if (o/(role+'.glb')).exists()else None,'hand_24frames_same_source':mp,'hand_24frames_scope_pass':motionpass,'hand_24fps_actual_encoded':encoded,'hand_motion_max_bone_length_error_m':val(motion,'max_bone_length_error_m')if mp else None,'user_artistic_approval':False,'full_episode_dynamic_approval':False,'visual_inspection':'Four camera views inspected as candidates, not production acceptance. '+notes[role]}
 hy=rd(o,'three_cpp_bridge_QA.json');wrap=rd(o,'connected_wrap_QA.json');blink=rd(o,'blink_anatomical_QA.json');reach=rd(o,'reach_diagnostic_QA.json');rb=rd(o,'reach_diagnostic_encoding_QA.json');rstream=(rb or {}).get('streams',[{}])[0];bmo=rd(o,'native_blink_motion_QA.json');be=rd(o,'native_blink_motion_encoding_QA.json');bst=(be or {}).get('streams',[{}])[0]
 m['three_cpp_actual_scene_camera_render']=bool(hy and hy['source_geometry_sha']==actual and hy['actual_three_scene_projection'] and hy['rendered_actual_Cpp'] and hy['exact_indices'] and hy['actual_glb_world_error_m']<1e-6 and (o/'three_cpp_bridge_four_view.jpg').exists())
 m['three_cpp_max_rgb8_mean_camera_agreement']=max([x['mean_absolute_rgb8_error_vs_native_camera']for x in (hy or {}).get('camera_cross_check',[])],default=None)
 m['connected_native_cloth_static_pass']=bool(wrap and wrap['geometry_sha']==actual and wrap['actual_connected_cloth_islands']==1 and wrap['verdict']=='PASS' and m['body_wardrobe_static_gate'])
 m['connected_cloth_shared_native_waist_vertices']=val(wrap,'actual_topology_shared_skirt_ring_vertices')
 m['human_source_indexed_closed_blink']=bool(blink and blink['base_geometry_sha']==actual and all(x['corrected_brow_max_delta_m']==0 for x in blink['eyes'].values()) and m['native_linked_facial_targets_exact'])
 m['native_reach_48frames_same_source']=bool(reach and reach['geometry_sha']==actual)
 m['native_reach_48frames_scope_pass']=bool(m['native_reach_48frames_same_source'] and reach['verdict']=='PASS' and len(reach['frames'])==48 and all(sum(x['self'].values())==sum(x['cross'].values())==0 for x in reach['frames']))
 m['native_reach_48frames_actual_encoded']=bool((o/'reach_diagnostic_preview.mp4').exists() and int(rstream.get('nb_read_frames',rstream.get('nb_frames',0)))==48 and float(rstream.get('duration',0))==2.0)
 m['native_reach_max_raw_self']=max([sum(x['self'].values())for x in (reach or {}).get('frames',[])],default=None)
 m['native_reach_max_raw_cross']=max([sum(x['cross'].values())for x in (reach or {}).get('frames',[])],default=None)
 m['native_reach_action_specific_pose_corrective_keys']=val(reach,'native_pose_corrective_keys',0)
 m['native_blink_motion_12frames_exact']=bool(bmo and bmo['geometry_sha']==actual and len(bmo['frames'])==12 and bmo['max_native_target_error_m']<1e-6 and (o/'native_blink_motion_preview.mp4').exists() and int(bst.get('nb_read_frames',bst.get('nb_frames',0)))==12)
 matrix.append(m)
pros=['Actual independent mesh and native rig per role','Actual C++ four-camera render per role','Native Blender body topology and linked expression targets','Three.js r180 actual GLB Scene and PerspectiveCamera projection consumed by a deterministic C++ raster (no WebGL screenshot)']
counts={k:sum(bool(x[k])for x in matrix)for k in ['actual_four_view','body_wardrobe_static_gate','native_blender_rig','body_ovm_strict_closed_pass','native_linked_facial_targets_exact','three_actual_glb_finite_buffer','three_cpp_actual_scene_camera_render','connected_native_cloth_static_pass','human_source_indexed_closed_blink','native_reach_48frames_same_source','native_reach_48frames_scope_pass','native_reach_48frames_actual_encoded','native_blink_motion_12frames_exact','hand_24frames_scope_pass','hand_24fps_actual_encoded','user_artistic_approval','full_episode_dynamic_approval']}
data={'cohort_roles':roles,'count':len(matrix),'counts':counts,'evidence':pros,'gate':'REVIEW_ONLY; art, integrated motion, full expressive anatomy, gestures, cloth deformation, lip sync, episode cinematography, user acceptance unresolved','limitations':['Static body/garment only; explicitly reported face/hair insert contacts not included in that pass. Human face uses integrated native head plus attached facial details, not fully fused face topology.','Turnarounds same studio lighting/camera directions, not exact locked hero style. Five sari-like designs now have actual connected single-cloth native tuck, no duplicate waist ring, but fabric still simplified and sometimes visibly rigid/straight.','All new native assets require character/art approval before storyboard or production episode integration.','Separate scoped 24-frame fingers and 48-frame actual explanatory reach wherever recorded; native local action-specific corrective keys only in the tested gesture. Full-body interaction, arbitrary clothing dynamics, continuity, walking, object contact and Telugu viseme animation not approved.','Exact static geometry GLBs (not skinned/animated GLBs) feed actual Three.js Node r180 scene and PerspectiveCamera projection into C++ z-buffer/shading raster. Browser WebGL screenshot unavailable; native Blender .blend retains editable rigs/actions.','Experimental Chinni Eevee toon pass was visually too flat; not used to establish production visual acceptance.'],'rows':matrix}
mp=PROOF/'cohort_acceptance_matrix.json';mp.write_text(json.dumps(data,indent=2))
# Compact exact source render montage, not generated illustration.
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',21)
for i in range(2):
 canv=Image.new('RGB',(1300,1590),(22,31,39));draw=ImageDraw.Draw(canv);draw.text((24,12),'ARKIES | ACTUAL NATIVE CHARACTER CANDIDATES • REVIEW ONLY',font=font,fill=(255,222,184))
 for j,k in enumerate(roles[i*6:(i+1)*6]):
  im=Image.open(O/k/'four_view.jpg').convert('RGB');im.thumbnail((1260,252));canv.paste(im,((1300-im.width)//2,48+j*255))
 canv.save(PROOF/f'cohort_4view_{i+1}.jpg',quality=87,subsampling=0)
# Native source proof, compact actual rendered sheets per role (all source files retained in packages)
for role in roles:
 o=O/role
 for n in ['four_view.jpg','face_views.jpg','expression_sheet.jpg','hand_detail_sheet.jpg','hand_motion_0p22_contact.jpg','native_45.png','three_cpp_bridge_four_view.jpg','reach_diagnostic_contact.jpg','native_blink_motion_contact.jpg']:
  if (o/n).exists():
   im=Image.open(o/n).convert('RGB');im.thumbnail((1300,800));im.save(PROOF/f'{role}_{Path(n).stem}.jpg',quality=84)
text=['# ARKIES women/family overnight review — exact selected source','', 'This is a technical preflight and artistic review, NOT a production approval.','', '## Counts']
for k,v in counts.items():text.append(f'- {k.replace("_"," ")}: {v}/{len(roles)}')
text+=['','## Scope and unresolved visual gates']+['- '+x for x in data['limitations']]+['','## Role inspection']
for m in matrix:text.append(f"- **{m['role']}** ({m['geometry_sha'][:12]}): {m['visual_inspection']}")
(PROOF/'README.md').write_text('\n'.join(text)+'\n')
# Smaller actual 4-view review pack. Additional native/face/hand proof separately available in per-role exact packages.
zpath=D/'ARKIES_Women_Family_12_Actual_Turnarounds_V2.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for q in [mp,PROOF/'README.md']+list(PROOF.glob('cohort_4view_*.jpg'))+[PROOF/f'{role}_four_view.jpg'for role in roles]:z.write(q,q.name)
with zipfile.ZipFile(zpath)as z:assert z.testzip()is None
assert zpath.stat().st_size<4950000
print(json.dumps(counts,indent=2),zpath,zpath.stat().st_size)
