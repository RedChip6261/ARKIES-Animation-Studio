"""Guarded source-preserving selection of an exact same-geometry weight
correction plus independently verified native action. Both 24/48 tests must pass."""
from pathlib import Path
import json,shutil,sys
R=Path(__file__).resolve().parents[1];role,base_name,reach_name=sys.argv[1:4];o=R/'output'/role;t=R/'output'/base_name;reach=R/'output'/reach_name;archive=R/'output'/(role+'_pre_final_weight_archive');archive.mkdir(exist_ok=True)
orig=json.load(open(o/'native.json'));trial=json.load(open(t/'native.json'));assert orig['geometrySHA']==trial['geometrySHA'];h=json.load(open(t/'hand_motion_0p22_QA.json'));a=json.load(open(reach/'reach_diagnostic_QA.json'));assert h['base_geometry_sha']==a['geometry_sha']==orig['geometrySHA'] and h['verdict']==a['verdict']=='PASS'
files=['native_blender_QA.json','native_facial_QA.json',role+'_native.blend',role+'_native_expression_rig.blend',role+'_hand_motion_0p22.blend','hand_motion_0p22_QA.json','hand_motion_0p22_contact.jpg','hand_motion_0p22_preview.mp4','hand_motion_encoding_QA.json',role+'_reach_diagnostic.blend','reach_diagnostic_QA.json','reach_diagnostic_frames.npz','reach_diagnostic_contact.jpg','reach_diagnostic_preview.mp4','reach_diagnostic_encoding_QA.json']
for n in files:
 if (o/n).exists():shutil.copy2(o/n,archive/n)
for n in ['native_blender_QA.json','hand_support_QA.json','hand_motion_0p22_QA.json','hand_motion_0p22_contact.jpg','hand_motion_0p22_preview.mp4','hand_motion_encoding_QA.json','reach_torso_reweight_QA.json','reach_reweight_QA.json']:
 if (t/n).exists():shutil.copy2(t/n,o/n)
for old,new in [(base_name+'_native.blend',role+'_native.blend'),(base_name+'_hand_motion_0p22.blend',role+'_hand_motion_0p22.blend')]:shutil.copy2(t/old,o/new)
for n in ['reach_diagnostic_QA.json','reach_diagnostic_frames.npz']:shutil.copy2(reach/n,o/n)
shutil.copy2(reach/(reach_name+'_reach_diagnostic.blend'),o/(role+'_reach_diagnostic.blend'))
for n in ['native_blender_QA.json','hand_support_QA.json','hand_motion_0p22_QA.json','reach_diagnostic_QA.json','reach_torso_reweight_QA.json','reach_reweight_QA.json']:
 p=o/n
 if p.exists():j=json.load(open(p));j['role']=role;p.write_text(json.dumps(j,indent=2))
print(role,'exact geometry',orig['geometrySHA'],'hand and reach PASS',flush=True)
