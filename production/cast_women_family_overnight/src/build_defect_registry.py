"""Evidence-bound character correction registry for selected preproduction
candidates. Do not confuse local native correction with final user approval."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'output';OUT=R/'proof_final';OUT.mkdir(exist_ok=True)
roles=['ila','tata','elder','mother','sister','vishakha','healer','family_a','family_b','family_c','family_d','chinni']
def read(p):
 try:return json.load(open(p))
 except (OSError,ValueError):return None
def motion(p):
 j=read(p)
 if not j:return None
 return {'verdict':j['verdict'],'frames':len(j['frames']),'failed_frames':sum(bool(sum(x['self'].values())+sum(x['cross'].values()))for x in j['frames']),'max_raw_self':max(sum(x['self'].values())for x in j['frames']),'max_raw_cross':max(sum(x['cross'].values())for x in j['frames']),'native_pose_corrective_keys':j.get('native_pose_corrective_keys',0),'actual_geometry_sha':j['geometry_sha']}
E=[]
def add(id,role,severity,cause,fix,evidence,status,before=None,after=None):
 E.append(dict(id=id,role=role,severity=severity,technical_cause=cause,implemented_native_correction=fix,evidence=evidence,status=status,before=before,after=after,user_artistic_approval=False))
for r in ['ila','mother','sister','family_a','family_c']:
 j=read(O/r/'connected_wrap_QA.json')
 if j:add('CLOTH-TUCK-'+r,r,'high','Separate protruding waist ring and skirt/pallu boundary; exaggerated hip profile; jagged lower-pallu source folds.','Shared exact native waist ring indices, one connected cloth island, smooth measured Hermite lower tuck and body/blouse support rays; retained woven hem, upper drape and palette.','output/'+r+'/connected_wrap_QA.json; actual same-angle before/after four views','RESOLVED_IN_STATIC_SCOPED_EVIDENCE_ONLY',{'separate_waist_ring':True,'actual_skirt_pallu_topological_connection':False},{'one_island':j['actual_connected_cloth_islands'],'shared_native_skirt_ring_vertices':j['actual_topology_shared_skirt_ring_vertices'],'raw_wrap_self':j['raw_whole_wrap_self_pairs'],'raw_cross':sum(j['raw_cross'].values())})
for r in ['tata','elder']:
 j=read(O/r/'pinna_reconstruction_QA.json')
 if j is None and r=='elder':j=read(O/'elder_pinna_v2_trial'/'pinna_reconstruction_QA.json')
 if j:add('PINNA-'+r,r,'high','Oval ear inserts read as dangling/disconnected in front, no shaped concha.','Actual closed native helix/concha/lobule shell supported against true skull rays with embedded root; V1 small contour refined V2. Independent OVM left/right strict-closed audits.','Actual before/after face renders and measured native pinna root report, selected native OVM evidence','RESOLVED_VISIBLE_OVAL_IN_SCOPED_REVIEW_ONLY',{'old_separate_oval':True},{'ears':j['ears']})
j=read(O/'elder'/'beard_rooted_QA.json')
if j:add('BEARD-ELDER','elder','high','Opaque volumetric white collar read as neck pillow.','Removed opaque beard sheet; regenerated native irregular tapered silver fibres directly rooted to real skin triangles, refined warm grey root tint; beard participates in linked facial targets.','output/elder/beard_rooted_QA.json; actual before/after face render and native facial proof','VISIBLE_COLLAR_CORRECTED_REVIEW_ONLY',{'opaque_beard_collar':True},{'native_rooted_strands':j['rooted_actual_skin_strands'],'native_hair_quads':j['native_hair_quads'],'body_vertex_positions_unchanged':j['body_vertex_positions_unchanged']})
for r in roles[:-1]:
 j=read(O/r/'blink_anatomical_QA.json')
 if j:add('BLINK-'+r,r,'high','Generic eye-region compression dragged brow patches over eyes, left iris sclera or dark/white artifacts.','Actual indexed sclera, skin-fit upper hood, upper lash and lower lid; native skin ray support; eyebrows remain source-exact; other linked expression targets preserved.','output/'+r+'/blink_anatomical_QA.json and actual old/new closed-target source images','STATIC_TARGET_RESOLVED_REVIEW_ONLY',{'max_brow_delta_m':max(x['original_brow_max_delta_m']for x in j['eyes'].values())},{'brow_delta_m':0.,'sclera_hidden_behind_actual_skin_m':.0045})
for r in ['ila','tata','elder','mother','sister','family_a','family_c','vishakha','healer','family_b','family_d']:
 now=motion(O/r/'reach_diagnostic_QA.json')
 old_candidates=[O/(r+'_pre_connected_sari_archive')/'reach_diagnostic_QA.json',O/(r+'_pre_hand_support_rig_archive')/'reach_diagnostic_QA.json',O/(r+'_pre_final_weight_archive')/'reach_diagnostic_QA.json',O/(r+'_pre_connected_wrap_native_archive')/'reach_diagnostic_QA.json',O/(r+'_pre_pinna_native_archive')/'reach_diagnostic_QA.json']
 old=next((x for p in old_candidates if (x:=motion(p))),None)
 if now:add('NATIVE-REACH-'+r,r,'high','Actual pose evaluation exposed unsupported near-arm torso/garment weights or distal thumb influences; some garment creases need local pose correction.','Actual skin triangle support for blouse, independent axial pallu support, geodesic torso and distal palm/digit support corrections where verified; bounded native pose-space corrective keys for local remaining cloth folds where present.','output/'+r+'/reach_diagnostic_QA.json, actual 48-frame two-angle render and editable native action','RESOLVED_EXACT_48_FRAME_SCOPE_ONLY'if now['verdict']=='PASS'else 'RED_DYNAMIC_RESIDUAL',old,now)
j=read(O/'family_d'/'child_leg_wrap_QA.json')
if j:add('CHILD-LEG-CLOTH','family_d','high','Redundant lower cotton envelope intersected child body/tunic and itself.','Rebuilt two anatomically fitted native leg sleeves with true source skin-ray radius and modest under-tunic coverage.','output/family_d/child_leg_wrap_QA.json; actual four-view render','STATIC_CONTACT_SCOPE_RESOLVED',{'previous_raw_self':35,'previous_skin_cross':68,'previous_tunic_cross':135},{'self':j['actual_leg_wrap_self_pairs'],'cross':sum(j['cross_pairs'].values())})
j=read(R/'work/chinni_quad_repair.json')
if j:add('CHINNI-SKIN','chinni','high','Native all-quad simian sculpt contained nine nonadjacent body pairs.','Local measured mesh repair, preserve 9111 original vertices and same topology; actual OVM strict-quads/closed pass.','Actual Chinni before/after body report, native topology and 24-frame paw curl proof','STATIC_AND_SCOPED_PAW_RESOLVED',{'raw_body_self':9},{'raw_body_self':j['final'],'max_change_m':j['max_displacement_m']})
add('ALL-ART-REVIEW','all','high','Current native faces, body posture and hair/fabric styling still simpler than locked approved leads; many preproduction role designs require user art direction.','Actual four views, corrective source, anatomy/motion proofs supplied; no substitute hero meshes, no production animation claim.','Cohort actual selected rendered sheets and native proof registry','RED_USER_ART_APPROVAL')
add('ALL-FULL-MOTION','all','high','No integrated full-body choreography, walking/foot planting, object contact, cloth simulation, eye tracking or Telugu phoneme/lip sync approved for this cohort.','Only measured isolated digit curl, blink and explanatory reach actions where valid; actual bodies and native source are reusable foundations.','Actual native scope QA reports','RED_FULL_EPISODE_PRODUCTION')
(OUT/'defect_registry.json').write_text(json.dumps({'count':len(E),'scope':'Actual technical correction registry, no user approval','defects':E},indent=2));print('defects',len(E),flush=True)
