import bpy,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature']
 for ob in list(bpy.data.objects):
  if ob!=r:bpy.data.objects.remove(ob,do_unlink=True)
 return s,r
def sig(r,ign=False):
 act=r.animation_data.action;rows=[]
 for fc in sorted(act.fcurves,key=lambda f:(f.data_path,f.array_index)):
  if ign and any(t in fc.data_path for t in ['"r-upper_arm"','"r-forearm"','"r-hand"']):continue
  rows.append([fc.data_path,fc.array_index,[[*p.co,*p.handle_left,*p.handle_right,p.interpolation]for p in fc.keyframe_points]])
 return hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
source=P.parent/'e002_benchmark_recovery/sources/E002_Opening_Prop_Continuity_Candidate.blend';cand=P/'E002_D01_RightArm_Action_ImmutableBake.blend'
s,r=load(source);orig_hash=sig(r,True);orig={}
for f in range(10,106):
 s.frame_set(f);bpy.context.view_layer.update();orig[f]=[r.pose.bones[n].head.copy()for n in ['r-upper_arm','r-forearm','r-hand']]
s,r=load(cand);candidate_hash=sig(r,True);assert candidate_hash==orig_hash
rows=[]
for f in range(10,106):
 s.frame_set(f);bpy.context.view_layer.update();S,E,W=[r.pose.bones[n].head.copy()for n in ['r-upper_arm','r-forearm','r-hand']];s0,e0,w0=orig[f];r0={'frame':f,'shoulder_delta_mm':(S-s0).length*1000,'upper_length_delta_mm':abs((E-S).length-(e0-s0).length)*1000,'fore_length_delta_mm':abs((W-E).length-(w0-e0).length)*1000,'elbow_delta_mm':(E-e0).length*1000,'wrist_delta_mm':(W-w0).length*1000};rows.append(r0)
maxlens=max(max(x['shoulder_delta_mm'],x['upper_length_delta_mm'],x['fore_length_delta_mm'])for x in rows);print('FIXED ARM',maxlens,'max elbow',max(q['elbow_delta_mm']for q in rows),'max wrist',max(q['wrist_delta_mm']for q in rows),flush=True)
assert maxlens<.01
(P/'body_motion_rig_action_qa.json').write_text(json.dumps({'exact_other_bones_action_hash':orig_hash,'action_hash_full':sig(r),'max_length_and_shoulder_error_mm':maxlens,'rows':rows},indent=2))
