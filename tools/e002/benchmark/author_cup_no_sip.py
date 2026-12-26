"""Scene S2 B3 native handoff plus low held cup. Preserve all source f18–52 actions.
New f53–89 never lift to lips, use exact cup-relative grip and level milk."""
import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;s.frame_set(52);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cup=bpy.data.objects['Buttermilk cup'];milk=bpy.data.objects['Buttermilk inside cup'];E0=capture(r);K0=capture(kr);eb=basis_capture(r);kb=basis_capture(kr);C=cup.matrix_world.copy();MC=milk.matrix_world.copy();HREL=C.inverted()@K0['FarHand'];delta=Vector(json.loads((P/'cup_no_sip_hold_probe.json').read_text())['best'])
# All original source actions are preserved on fake users; duplicate only changed actions.
objects=[r,kr,cup,milk]
keys=[o.data.shape_keys for o in (milk,hero) if o.data.shape_keys]
vals={k.name:{x.name:x.value for x in k.key_blocks}for k in keys}
oldacts={}
for o in objects+keys:
 if o.animation_data and o.animation_data.action:
  a=o.animation_data.action;a.use_fake_user=True;oldacts[o.name]=a
  o.animation_data.action=a.copy();o.animation_data.action.name='S2 B3 no-sip native '+o.name
# Snapshot all original action channels f18–52 for equality check after new keys.
def action_signature(a):
 if not a:return {}
 return {(fc.data_path,fc.array_index):[float(fc.evaluate(f))for f in range(18,53)]for fc in a.fcurves}
before={n:action_signature(a)for n,a in oldacts.items()}
rows=[]
for f in range(53,90):
 s.frame_set(f);restore(r,eb);restore(kr,kb);t=(f-52)/37.;u=t*t*(3-2*t)
 M=C.copy();M.translation+=delta*u
 A=solve_arm(kr,'Far',M@HREL,K0,limit=52)
 if not A:raise RuntimeError(('no sip arm solve failed',f))
 apply_absolute(kr,A[0])
 # Small deliberate gaze follow as hand lowers. The exact body/head rig is retained;
 # head does not rotate around a detached pivot because source local translation is unchanged.
 # No speaking face/lip change or sip.
 cup.matrix_world=M;milk.matrix_world=M@C.inverted()@MC;bpy.context.view_layer.update()
 for rig in (r,kr):
  for b in rig.pose.bones:
   for prop in ('location','rotation_quaternion','scale'):b.keyframe_insert(prop,frame=f)
 for ob in (cup,milk):
  ob.rotation_mode='QUATERNION'
  for prop in ('location','rotation_quaternion','scale'):ob.keyframe_insert(prop,frame=f)
 for ks in keys:
  for n,v in vals[ks.name].items():ks.key_blocks[n].value=v;ks.key_blocks[n].keyframe_insert('value',frame=f)
 rows.append({'frame':f,'cup_xyz':list(M.translation),'wrist_deg':A[1],'grip_matrix_error':max(abs(x-y)for a,b in zip(kr.pose.bones['FarHand'].matrix,M@HREL)for x,y in zip(a,b))});print('NO_SIP_NATIVE',rows[-1],flush=True)
for o in objects+keys:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    if k.co.x>=53 and k.co.x<=89:k.interpolation='LINEAR'
after={o.name:action_signature(o.animation_data.action)for o in objects+keys if o.name in before}
# Integer source frame evaluations must remain exactly unchanged.
maxdiff=0
for n,b in before.items():
 a=after[n]
 for key,vals0 in b.items():
  if key not in a:raise RuntimeError(('missing old channel',n,key))
  maxdiff=max(maxdiff,max(abs(x-y)for x,y in zip(vals0,a[key])))
assert maxdiff<1e-6,('prefix differs',maxdiff)
s.frame_start=18;s.frame_end=89;s.render.fps=24;s.render.fps_base=1;s.frame_set(52);bpy.context.view_layer.update()
(P/'cup_no_sip_authoring.json').write_text(json.dumps({'native_new_frames':rows,'prefix_max_fcurve_difference':maxdiff,'source_scope':[18,89]},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Cup_Handoff_NoSip_Benchmark_Candidate.blend'),compress=True)
