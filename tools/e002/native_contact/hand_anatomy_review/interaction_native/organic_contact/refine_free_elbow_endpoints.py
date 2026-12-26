"""Smooth natural free-arm elbow arc at beginning/end. The 96-frame contact
diagnostic is untouched exactly; only outer non-contact poses retargeted."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from elder_native_pose import capture,arm_aim,apply_absolute
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature']
def smooth(a,b,t):
 x=max(0.,min(1.,(t-a)/(b-a)));return x*x*(3-2*x)
old=r.animation_data.action;old.use_fake_user=True;new=old.copy();new.name='Organic native contact with safe free elbow endpoints'
hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update()
poses={}
for f in [*range(1,25),*range(121,145)]:
 s.frame_set(f);bpy.context.view_layer.update();poses[f]=capture(r)
r.animation_data.action=new
rows=[]
for f,orig in poses.items():
 s.frame_set(f);bpy.context.view_layer.update()
 # restore source exact pose (other new endpoint keys never influence this sample)
 apply_absolute(r,orig)
 original_q={p.name:p.rotation_quaternion.copy()for p in r.pose.bones}
 a=-12*(1-smooth(1,24,f)) if f<=24 else -12*smooth(132,144,f)
 p=r.pose.bones;S=p['r-upper_arm'].head.copy();W=p['r-hand'].head.copy();E=p['r-forearm'].head.copy();ax=(W-S).normalized();C=S+ax*(E-S).dot(ax);En=C+Quaternion(ax,math.radians(a))@(E-C);out={'r-upper_arm':arm_aim(orig['r-upper_arm'],S,En),'r-forearm':arm_aim(orig['r-forearm'],En,W),'r-hand':orig['r-hand']}
 for fi in range(1,6):
  for j in range(1,4):
   n=f'r-finger-{fi}-{j}';pn=r.data.bones[n].parent.name;out[n]=out[pn]@(orig[pn].inverted()@orig[n])
 apply_absolute(r,out)
 for n in out:
  pb=p[n];q=pb.rotation_quaternion.copy()
  if q.dot(original_q[n])<0:q.negate();pb.rotation_quaternion=q
  for prop in ('location','rotation_quaternion','scale'):pb.keyframe_insert(prop,frame=f,group=pb.name)
 rows.append({'frame':f,'free_elbow_offset_deg':a,'wrist_deg':math.degrees((W-En).angle(p['r-hand'].tail-W))})
for o in s.objects:o.hide_viewport=hidden[o.name]
Path('free_endpoint_timeline.json').write_text(json.dumps(rows,indent=2));s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Organic_Arm_Contact_V3.blend'))
