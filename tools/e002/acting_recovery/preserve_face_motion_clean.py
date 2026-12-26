import bpy,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;root=P.parent
def hash_action(action,ignore=()):
 data=[]
 for fc in sorted(action.fcurves,key=lambda f:(f.data_path,f.array_index)):
  if any(t in fc.data_path for t in ignore):continue
  data.append([fc.data_path,fc.array_index,[[*p.co,*p.handle_left,*p.handle_right,p.interpolation]for p in fc.keyframe_points]])
 return hashlib.sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest()
def inspect():
 r={}
 for o in bpy.data.objects:
  if o.type=='ARMATURE' and o.animation_data and o.animation_data.action:r[o.name]=hash_action(o.animation_data.action)
 for n in ('Lakshmi unique elderly female body','E002 / 008 • animated geometry'):
  o=bpy.data.objects[n];k=o.data.shape_keys;r[n]=hash_action(k.animation_data.action,('Warm reassurance expression','Worried quiet expression','Tender listening','Connected upper lid'))
 return r
source=root/'e002_benchmark_recovery/sources/E002_Opening_Prop_Continuity_Candidate.blend';cand=P/'E002_Connected_Face_D01_4s_Candidate.blend'
bpy.ops.wm.open_mainfile(filepath=str(source));a=inspect()
bpy.ops.wm.open_mainfile(filepath=str(cand));b=inspect()
print('EXACT',a==b,a,b,flush=True);assert a==b
# Reopened curve actions have all 96 sampled frames and actual curve evaluation varies with blink.
o=bpy.data.objects['Lakshmi upper lid'];c=o.data.animation_data.action;assert c
curves=[fc for fc in c.fcurves if fc.data_path.endswith('.co')];assert len(curves)>0 and all(len(fc.keyframe_points)==96 for fc in curves)
s=bpy.context.scene;points=[]
for f in [20,21,22,40,75,76,77,88,96,105]:
 s.frame_set(f);bpy.context.view_layer.update();p=o.data.splines[0].points[12];points.append({'frame':f,'center_xyz':list(p.co[:3]),'blink':bpy.data.objects['Lakshmi unique elderly female body'].data.shape_keys.key_blocks['Natural eyelid blink'].value})
print('ACTUAL CURVE',points,flush=True)
(P/'face_motion_preservation.json').write_text(json.dumps({'action_hashes_source':a,'action_hashes_candidate':b,'exact':a==b,'upper_lid_curve_channels':len(curves),'native_frame_keys':96,'actual_lid_center_samples':points},indent=2))
