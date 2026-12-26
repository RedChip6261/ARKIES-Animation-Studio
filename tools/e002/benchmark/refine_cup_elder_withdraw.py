"""Resolve actual thumb/pinky crossing by continued elder release, preserve cup path."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];a=r.animation_data.action;a.use_fake_user=True;r.animation_data.action=a.copy();r.animation_data.action.name='S2 B3 continued released elder hand away from held cup'
offset=Vector(json.loads((P/'cup_elder_withdraw_probe.json').read_text())['best']);edit=['l-upper_arm','l-forearm','l-hand']
def sign(action,first,last):return {(f.data_path,f.array_index):[float(f.evaluate(k))for k in range(first,last+1)]for f in action.fcurves}
prefix=sign(a,18,52);whole=sign(a,18,89);rows=[]
for f in range(53,90):
 s.frame_set(f);bpy.context.view_layer.update();E0=capture(r);H=E0['l-hand'].copy();t=min(1,max(0,(f-52)/11));u=t*t*(3-2*t);H.translation+=offset*u
 A=solve_arm(r,'l',H,E0,limit=46)
 if not A:raise RuntimeError(('elder release solve failed',f))
 apply_absolute(r,A[0])
 for n in edit:
  for prop in ('location','rotation_quaternion','scale'):r.pose.bones[n].keyframe_insert(prop,frame=f)
 rows.append({'frame':f,'wrist_deg':A[1],'withdraw_xyz_mm':list(offset*u*1000)});print('WITHDRAW_NATIVE',f,A[1],flush=True)
for fc in r.animation_data.action.fcurves:
 if any(fc.data_path.startswith('pose.bones["'+n+'"].')for n in edit):
  for k in fc.keyframe_points:
   if 53<=k.co.x<=89:k.interpolation='LINEAR'
newprefix=sign(r.animation_data.action,18,52);newwhole=sign(r.animation_data.action,18,89)
mx=max(max(abs(x-y)for x,y in zip(v,newprefix[k]))for k,v in prefix.items());othermax=max(max(abs(x-y)for x,y in zip(v,newwhole[k]))for k,v in whole.items()if not any(k[0].startswith('pose.bones["'+n+'"].')for n in edit))
assert mx<1e-6 and othermax<1e-6
(P/'cup_elder_withdraw_authoring.json').write_text(json.dumps({'rows':rows,'prefix_max_fcurve_delta':mx,'unedited_elder_channels_max_delta':othermax},indent=2))
s.frame_set(18);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Cup_Handoff_NoSip_V2_Benchmark_Candidate.blend'),compress=True)
