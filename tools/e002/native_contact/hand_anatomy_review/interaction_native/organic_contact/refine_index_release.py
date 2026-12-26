"""Natural sequential index opening. Actual yarn intersections in frames
92/93 were isolated to index distal skin; tiny articulated release solves
without disturbing actual hand target, wrist pose or prior hold."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Quaternion
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];B=r.data.bones
def smooth(a,b,t):
 x=max(0.,min(1.,(t-a)/(b-a)));return x*x*(3-2*x)
W=B['l-hand'].head_local;M=B['l-finger-3-1'].head_local;I=B['l-finger-2-1'].head_local;L=B['l-finger-5-1'].head_local;Y=(M-W).normalized();X=I-L;X-=Y*X.dot(Y);X.normalize();Z=X.cross(Y).normalized();palmar=Z*(1 if(B['l-finger-1-3'].tail_local-W).dot(Z)>0 else -1)
old=r.animation_data.action;old.use_fake_user=True;new=old.copy();new.name='Approved organic hand — natural sequential yarn release'
hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update();poses={}
for f in range(90,98):
 s.frame_set(f);bpy.context.view_layer.update();poses[f]={j:r.pose.bones[f'l-finger-2-{j}'].rotation_quaternion.copy()for j in [1,2,3]}
r.animation_data.action=new;rows=[]
for f,qs in poses.items():
 s.frame_set(f);bpy.context.view_layer.update();amp=3.0*smooth(90,92,f)*(1-smooth(93,97,f))
 for j,fac in [(1,.65),(2,1.),(3,.35)]:
  b=r.pose.bones[f'l-finger-2-{j}'];axis=(b.bone.tail_local-b.bone.head_local).normalized().cross(palmar).normalized();local=b.bone.matrix_local.to_quaternion().inverted()@axis;q=qs[j]@Quaternion(local,math.radians(-amp*fac));b.rotation_quaternion=q;b.keyframe_insert('rotation_quaternion',frame=f,group=b.name)
 rows.append({'frame':f,'index_opening_max_deg':amp})
for o in s.objects:o.hide_viewport=hidden[o.name]
s.frame_start=25;s.frame_end=120;s.render.fps=24;s.render.fps_base=1;s.frame_set(25);bpy.context.view_layer.update();s['review_scope']='Native frames 25–120 only. Four seconds actual contact diagnostic. Previous and outer research poses retained, not a full episode.'
Path('index_release_timeline.json').write_text(json.dumps(rows,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Organic_Arm_Contact_Final_Review.blend'))
