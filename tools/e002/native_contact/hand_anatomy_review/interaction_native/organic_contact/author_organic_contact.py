"""Re-author real native elderly contact action for approved organic arms.
Old action remains in input immutable checkpoint; actual skin assets unchanged.
Analytic fixed-length elbow circle with wrist-limit/old-elbow proximity,
torso turn and gentle rise/weight transfer while feet stay constrained.
"""
import bpy,sys,json,math,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from elder_native_pose import capture,basis_capture,restore,arm_aim,apply_absolute,lean,pelvis_sink,spin_world
sys.path.insert(0,str(Path(__file__).resolve().parent));from fit_rigid_bangles import apply_shift
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];kr=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'))
held=json.load(open('held_pose_candidate.json'));bands=json.load(open('held_bands.json'));support=json.load(open('support_pose_candidate.json'))
def smooth(a,b,t):
 u=max(0.,min(1.,(t-a)/(b-a)));return u*u*(3-2*u)
def pulse(a,b,c,d,t):return smooth(a,b,t)*(1-smooth(c,d,t))
def closest(sd,H,orig,limit=35.,shoulder=None,active=False,free=1.):
 B=r.data.bones;P=r.pose.bones;S=shoulder if shoulder is not None else P[sd+'-upper_arm'].head.copy();W=H.translation.copy();a=B[sd+'-upper_arm'].length;c=B[sd+'-forearm'].length;D=W-S;dist=D.length
 if not abs(a-c)+.001<dist<a+c-.001:
  if active:raise ValueError(f'{sd} contact reach invalid {dist}')
  W=S+D.normalized()*max(abs(a-c)+.004,min(a+c-.004,dist));H.translation=W;D=W-S;dist=D.length
 ax=D.normalized();along=(a*a-c*c+dist*dist)/(2*dist);C=S+along*ax;rad=math.sqrt(max(0,a*a-along*along));Y=H.to_quaternion()@Vector((0,1,0));pref=orig[sd+'-forearm'].translation-C;pref-=pref.dot(ax)*ax
 if pref.length<1e-7:pref=Vector((0,-1,0))-ax*ax.dot(Vector((0,-1,0)))
 pref.normalize()
 def poles(Y):
  opt=W-Y*c-C;opt-=opt.dot(ax)*ax
  if opt.length<1e-8:opt=pref
  opt.normalize();signed=math.atan2(ax.dot(pref.cross(opt)),pref.dot(opt))
  def get(x):
   E=C+(Quaternion(ax,signed*x)@pref)*rad;return E,math.degrees((W-E).angle(Y))
  return get
 get=poles(Y);E,ang=get(0)
 # During free approach/release, favor old low elbow route and neutral wrist
 # over twisting the elbow up against the saree. No orientation edits during
 # actual constrained thread/palm contact.
 if not active and ang>limit:
  want=(W-E).normalized();cor=max(0,ang-(limit-4))*free;rot=Y.rotation_difference(want);q=Quaternion().slerp(rot,min(1,cor/max(ang,1e-6)));qq=q@H.to_quaternion();H=qq.to_matrix().to_4x4();H.translation=W;Y=qq@Vector((0,1,0));get=poles(Y);E,ang=get(0)
 if ang>limit:
  E2,a2=get(1)
  if a2>limit+.1:
   if active:raise ValueError(f'{sd} held wrist cannot meet {limit}: {a2}')
   want=(W-E2).normalized();rot=Y.rotation_difference(want);q=Quaternion().slerp(rot,min(1,max(0,a2-limit+3)/max(a2,1e-6)));qq=q@H.to_quaternion();H=qq.to_matrix().to_4x4();H.translation=W;Y=qq@Vector((0,1,0));get=poles(Y);E,ang=get(0);E2,a2=get(1)
  if ang>limit:
   lo=0;hi=1
   for _ in range(12):
    m=(lo+hi)*.5;em,am=get(m)
    if am>limit:lo=m
    else:hi=m
   E,ang=get(hi)
 out={sd+'-upper_arm':arm_aim(orig[sd+'-upper_arm'],S,E),sd+'-forearm':arm_aim(orig[sd+'-forearm'],E,W),sd+'-hand':H}
 for fi in range(1,6):
  for j in range(1,4):
   n=f'{sd}-finger-{fi}-{j}';pn=B[n].parent.name;out[n]=out[pn]@(orig[pn].inverted()@orig[n])
 return out,ang,E
def blend_delta(D,t):
 Q=Quaternion().slerp(D.to_quaternion(),t);M=Q.to_matrix().to_4x4();M.translation=D.translation*t;return M
# Sample immutable original pose history before replacing only elder action.
hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update();old=[]
for f in range(1,145):
 s.frame_set(f);bpy.context.view_layer.update();old.append((capture(r),basis_capture(r)))
ref=old[81][0];delta={sd:ref[sd+'-hand'].inverted()@Matrix(held['H'+sd])for sd in 'lr'}
delta['r']=Matrix(support['old_Hr']).inverted()@Matrix(support['Hr'])
original_action=r.animation_data.action;original_action.use_fake_user=True;original_action.name='Prior rejected organic-arm contact guide (preserved)'
r.animation_data.action=bpy.data.actions.new('Organic wrist approach and thread adjustment — native')
rows=[];prev={}
for f in range(1,145):
 s.frame_set(f);orig,basis=old[f-1];restore(r,basis);t=(f-1)/24;uL=pulse(.8,2.64,3.67,5.55,t);uR=pulse(.15,1.45,4.55,5.65,t);contactL=uL>=.95;contactR=uR>=.96
 reach=smooth(.02,.82,max(uL,uR));turn=held['turn']*reach;tilt=held['tilt']*reach
 # Small coordinated whole-body rise and settle before/after contact;
 # original fixed planted feet are the IK targets.
 # Preserve the exact native planted body/leg IK pose. Added torso turn
 # is the actual shoulder-routing movement; no unnecessary root drift.
 if abs(turn)>1e-6:spin_world(r,'spine-3',Vector((0,0,1)),math.radians(turn))
 if abs(tilt)>1e-6:lean(r,tilt)
 # Actual original native finger joint movements and relative thumb/index grip
 # still guide their independently articulated new positions.
 Hl=orig['l-hand']@blend_delta(delta['l'],smooth(.05,.86,uL));Hr=orig['r-hand']@blend_delta(delta['r'],smooth(.03,.76,uR))
 Hr.translation+=Vector((.003,.002,.001))*(1-uR)
 # Fixed native lengths; prefer the original low elbow route, never scaling.
 M,la,le=closest('l',Hl,orig,limit=34 if contactL else 32,active=contactL,free=1-smooth(.55,.95,uL));N,ra,re=closest('r',Hr,orig,limit=35 if contactR else 34,active=contactR,free=1-smooth(.48,.93,uR))
 apply_absolute(r,{**M,**N})
 for pb in r.pose.bones:
  q=pb.rotation_quaternion.copy()
  if pb.name in prev and q.dot(prev[pb.name])<0:q.negate();pb.rotation_quaternion=q
  prev[pb.name]=q.copy()
  for prop in ('location','rotation_quaternion','scale'):pb.keyframe_insert(prop,frame=f,group=pb.name)
 rows.append({'frame':f,'left_wrist_deg':la,'right_wrist_deg':ra,'left_contact':contactL,'right_support':contactR,'reach':reach,'torso_turn_deg':turn,'torso_lean_delta_deg':tilt,'feet_drift_mm':{sd:1000*(r.pose.bones[sd+'-foot'].head-orig[sd+'-foot'].translation).length for sd in 'lr'},'left_elbow':list(le),'right_elbow':list(re),'left_wrist':list(r.pose.bones['l-hand'].head),'right_wrist':list(r.pose.bones['r-hand'].head)})
 if f%12==0:print('NATIVE',f,'wrist',la,ra,flush=True)
# Exact original approved metal geometry, rigid position adjustments only.
for o in s.objects:o.hide_viewport=hidden[o.name]
s.frame_set(82);bpy.context.view_layer.update()
for sd in 'lr':apply_shift(s,sd,bands[sd]['p'])
s.frame_start=1;s.frame_end=144;s.render.fps=24;s.render.fps_base=1;s.frame_set(1);bpy.context.view_layer.update()
Path('organic_contact_timeline_v2.json').write_text(json.dumps(rows,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Organic_Arm_Contact_V2.blend'))
