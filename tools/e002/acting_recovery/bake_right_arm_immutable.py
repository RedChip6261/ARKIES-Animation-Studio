import bpy,math,json
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature']
# Work only in transient isolated rig source, not original file. Remove unrelated depsgraph burden.
for ob in list(bpy.data.objects):
 if ob!=r:bpy.data.objects.remove(ob,do_unlink=True)
orig_action=r.animation_data.action;new_action=orig_action.copy();new_action.name='D01_RIGHT_ARM_SETTLE_ACTION_ONLY';r.animation_data.action=new_action
src=(P/'body_pose_probe.py').read_text();exec(src[src.index('def move_side'):src.index('def tree')].replace('S1=S+Vector((.002,-.001,-.003))*amp','S1=S.copy()'))
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def amp(frame):return smooth((frame-10)/30)*(1-smooth((frame-40)/42))
rows=[]
for frame in range(10,106):
 r.animation_data.action=orig_action;s.frame_set(frame);bpy.context.view_layer.update();a=amp(frame)
 q=move_side('r',a) if a>1e-7 else {}
 samples={n:(r.pose.bones[n].location.copy(),r.pose.bones[n].rotation_quaternion.copy(),r.pose.bones[n].scale.copy())for n in ['r-upper_arm','r-forearm','r-hand']}
 r.animation_data.action=new_action;s.frame_set(frame);bpy.context.view_layer.update()
 for n,(loc,rot,scale) in samples.items():
  pb=r.pose.bones[n];pb.location=loc;pb.rotation_quaternion=rot;pb.scale=scale;pb.keyframe_insert('location',frame=frame);pb.keyframe_insert('rotation_quaternion',frame=frame);pb.keyframe_insert('scale',frame=frame)
 rows.append({'frame':frame,'amplitude':a,**q})
 if frame%8==0:print('RIG_ONLY_BAKED',frame,flush=True)
(P/'body_motion_pose_authoring.json').write_text(json.dumps(rows,indent=2))
r.animation_data.action=new_action;s.frame_set(10);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_D01_RightArm_Action_ImmutableBake.blend'),compress=True)
print('SAVED_ACTION',len(rows),flush=True)
