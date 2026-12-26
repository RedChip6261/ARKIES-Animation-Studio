"""Native, authored silent two-actor right-wrist free-yarn adjustment fixture.
Actual source actors, approved hand anatomy, fixed native arm lengths, body
and head response, actual yarn-tail keys. Not a full knot retying simulation.
"""
import math,bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from elder_native_pose import capture,basis_capture,restore,smooth,spin_world,lean,pelvis_sink,arm_aim,arm_target,apply_absolute,shifted

def pulse(a,b,c,d,t):return smooth(a,b,t)*(1-smooth(c,d,t))
def mlerp(a,b,t):
 m=a.to_quaternion().slerp(b.to_quaternion(),t).to_matrix().to_4x4();m.translation=a.translation.lerp(b.translation,t);return m

def natural_fk(r,sd,H,p):
 B=r.data.bones;w=B[sd+'-hand'].head_local;m=B[sd+'-finger-3-1'].head_local;i=B[sd+'-finger-2-1'].head_local;little=B[sd+'-finger-5-1'].head_local;y=(m-w).normalized();x=i-little;x-=y*x.dot(y);x.normalize();z=x.cross(y).normalized();palmar=z*(1 if(B[sd+'-finger-1-3'].tail_local-w).dot(z)>0 else -1);baseangles={3:(17,28,12),4:(21,32,14),5:(25,35,15)};out={sd+'-hand':H}
 def local(b,v):return b.matrix_local.to_quaternion().inverted()@v.normalized()
 for fi in range(1,6):
  for j in range(1,4):
   name=f'{sd}-finger-{fi}-{j}';b=B[name];pn=b.parent.name;rel=B[pn].matrix_local.inverted()@b.matrix_local;direction=(b.tail_local-b.head_local).normalized();axis=local(b,direction.cross(palmar))
   if fi==1:
    if j==1:
     target=(B[sd+'-finger-2-1'].head_local-b.head_local).normalized();q=Quaternion().slerp(direction.rotation_difference(target),p[0]);R=b.matrix_local.to_quaternion();rot=R.inverted()@q@R@Quaternion(axis,math.radians(p[1]))
    else:rot=Quaternion(axis,math.radians(p[j]))
   elif fi==2:
    rot=Quaternion(axis,math.radians(p[3+j]));
    if j==1:rot=Quaternion(local(b,palmar),math.radians(p[7]))@rot
   else:
    rot=Quaternion(axis,math.radians(baseangles[fi][j-1]*p[8]));
    if j==1:rot=Quaternion(local(b,palmar),math.radians([0,0,0,0,-3,-6][fi]*p[9]))@rot
   out[name]=out[pn]@rel@rot.to_matrix().to_4x4()
 return out
class NativeInteraction:
 def __init__(self,s):
  self.s=s;self.r=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Lakshmi'));self.kr=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'));self.hero=next(o for o in s.objects if o.name.endswith('animated geometry'));self.body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));self.proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
  s.frame_set(64);bpy.context.view_layer.update();self.orig=capture(self.r);self.base=basis_capture(self.r);self.krest={b.name:b.matrix_local.copy()for b in self.kr.data.bones};self.kbasis=basis_capture(self.kr);s.frame_set(1);bpy.context.view_layer.update();self.rest=capture(self.r);s.frame_set(64);bpy.context.view_layer.update()
  info=json.load(open('verified_hold_pose.json'));self.left=info['candidate'];self.Hl=Matrix(self.left['matrix']['l-hand']);self.Hr=self.orig['r-hand'];self.Lpole=info['row']['left_swivel'];self.Rpole=-45;self.tilt=16.;self.sink=0.
  if Path('natural_support_sink.json').exists():
   better=json.load(open('natural_support_sink.json'));self.Rpole=better['row']['right_swivel'];self.tilt=better['row']['tilt'];self.sink=better['row']['sink'];self.Hr=Matrix(better['right_hand_matrix'])
  self.stage_shift=Vector((.028,0,0));self.stage_orig={n:Matrix.Translation(self.stage_shift)@m for n,m in self.orig.items()};self.goal=Vector(self.left['goal']);self.approach=(self.goal-self.Hl.translation).normalized();self.tailid=self.left['tail'];assert self.tailid==19
  # The previously generated tail shape key is restricted to actual original
  # existing yarn vertices. Retarget tension to the elevated free end grasped.
  self.keys=self.hero.data.shape_keys.key_blocks;base=self.keys['Basis'];pull=self.keys['Actual free black yarn pull'];settle=self.keys['Actual free black yarn settle'];
  for i in range(27117,27229):
   p=base.data[i].co.copy();a=pull.data[i].co-p;b=settle.data[i].co-p
   pull.data[i].co=p+a*(.30 if i<27173 else 5/1.8);settle.data[i].co=p+b*(.5 if i<27173 else 2.5/1.2)
  self.tailroot=Vector(np.mean([list(base.data[i].co)for i in range(27173,27181)],axis=0));self.tailtip=Vector(np.mean([list(base.data[i].co)for i in range(27221,27229)],axis=0));d=self.tailtip-self.tailroot;self.taildir=d.normalized();self.tailweight=smooth(0,1,(self.goal-self.tailroot).dot(d)/d.length_squared)
  self.pinch=list(self.left['angles']);self.relax=[.22,2.,8.,10.,12.,20.,10.,0.,.65,.5]
  # Explicit native action creation, not reuse of time-shifted cached geometry.
  self.r.animation_data_clear();self.kr.animation_data_clear();self.hero.data.shape_keys.animation_data_clear()
  for o in (self.body,self.proxy):
   if o.data.shape_keys:o.data.shape_keys.animation_data_clear()
 def hero_pose(self,t):
  s=self.s;r=self.kr;restore(r,self.kbasis);support=pulse(.15,1.45,4.65,5.75,t);tug=pulse(3.02,3.43,3.60,4.03,t);react=pulse(3.12,3.36,3.74,4.4,t);look=1-pulse(.7,2.1,4.0,5.6,t)
  # Still seated on actual original pelvis/feet. Small natural chest response,
  # head turns to wrist and looks back toward Ammamma after release.
  spin_world(r,'Chest',Vector((0,0,1)),math.radians(1.0*support-.55*react));X=(self.krest['NearUpperArm'].translation-self.krest['FarUpperArm'].translation).normalized();spin_world(r,'Chest',X,math.radians(.7*support+.55*react))
  spin_world(r,'Neck',Vector((0,0,1)),math.radians(2.*look));spin_world(r,'Head',Vector((0,0,1)),math.radians(7.*look));spin_world(r,'Head',X,math.radians(-2.*look+4.*support-3.*react))
  # Fixed lengths from actual source markers. Right wrist is lifted gently,
  # settles against supporting palm and rolls subtly with the tug.
  orig=self.krest;out={}
  for prefix in ('Near','Far'):
   S=r.pose.bones[prefix+'UpperArm'].head.copy();E0=orig[prefix+'Forearm'].translation.copy();W0=orig[prefix+'Hand'].translation.copy();a=r.data.bones[prefix+'UpperArm'].length;b=r.data.bones[prefix+'Forearm'].length
   W=W0+(Vector((.002,-.005,.007))*support+Vector((-.004,.003,.003))*react if prefix=='Far' else Vector((0,0,.002))*react);d=W-S;ln=d.length;axis=d.normalized();along=(a*a-b*b+ln*ln)/(2*ln);rad=math.sqrt(max(0,a*a-along*along));C=S+axis*along;pole=E0-C;pole-=axis*pole.dot(axis);pole.normalize();E=C+pole*rad
   out[prefix+'UpperArm']=arm_aim(orig[prefix+'UpperArm'],S,E);out[prefix+'Forearm']=arm_aim(orig[prefix+'Forearm'],E,W)
   H=orig[prefix+'Hand'].copy();H.translation=W;q=H.to_quaternion();q=Quaternion((W-E).normalized(),math.radians((2.4*support+2.1*react)if prefix=='Far'else .4*react))@q;H=q.to_matrix().to_4x4();H.translation=W;out[prefix+'Hand']=H
   # Actual source digit surfaces respond via native small flexions; source
   # pose and geometry preserved, not a static actor pasted into footage.
   B=r.data.bones;wr=B[prefix+'Hand'].head_local;mid=B[prefix+'Digit1_0'].head_local;index=B[prefix+'Digit0_0'].head_local;little=B[prefix+'Digit3_0'].head_local;y=(mid-wr).normalized();x=index-little;x-=y*x.dot(y);x.normalize();z=x.cross(y).normalized();palmar=z*(1 if(B[prefix+'Digit4_2'].tail_local-wr).dot(z)>0 else -1)
   for fi in range(5):
    for j in range(3):
     n=prefix+f'Digit{fi}_{j}';b0=B[n];pn=b0.parent.name;rel=orig[pn].inverted()@orig[n];dir=(b0.tail_local-b0.head_local).normalized();axis0=dir.cross(palmar).normalized();loc=b0.matrix_local.to_quaternion().inverted()@axis0;amount=(support*(1.7+.5*fi)+react*(1.6+.55*fi))*(1 if j==0 else .65 if j==1 else .35) if prefix=='Far'else react*.7;rot=Quaternion(loc,math.radians(amount));out[n]=out[pn]@rel@rot.to_matrix().to_4x4()
  apply_absolute(r,out)
  # Existing black thread tails actually deform. Loops remain snug, no full
  # knot topology/winding claim; tug followed by retained settled free end.
  pull=pulse(2.98,3.47,3.58,3.95,t);settle=smooth(3.48,4.04,t);self.keys['Actual free black yarn pull'].value=pull;self.keys['Actual free black yarn settle'].value=settle;bpy.context.view_layer.update();F=r.pose.bones['FarForearm'].matrix@r.data.bones['FarForearm'].matrix_local.inverted();return F,pull,settle
 def pose(self,f):
  # Hide evaluated non-rig objects only during native transform solving; all
  # actual geometry restored before audit/render. This is CPU bookkeeping,
  # not render visibility masking.
  hidden={o.name:o.hide_viewport for o in self.s.objects}
  for o in self.s.objects:
   if o.type!='ARMATURE':o.hide_viewport=True
  bpy.context.view_layer.update()
  try:return self._solve(f)
  finally:
   for o in self.s.objects:o.hide_viewport=hidden[o.name]
   bpy.context.view_layer.update()
 def _solve(self,f):
  t=(f-1)/24;F,pull,settle=self.hero_pose(t);r=self.r;restore(r,self.base);reach=pulse(.05,2.0,4.5,5.8,t);uR=pulse(.15,1.45,4.55,5.65,t);uL=pulse(.8,2.64,3.67,5.55,t);close=pulse(.90,1.90,4.58,5.15,t)
  pel=r.pose.bones['pelvis'];m=pel.matrix.copy();m.translation+=self.stage_shift;pel.matrix=m;bpy.context.view_layer.update()
  if self.sink:pelvis_sink(r,self.sink,self.stage_orig,shift=.003*reach)
  tilt=self.tilt;lean(r,tilt)
  # Native head/neck counterbalances the lean and tracks wrist, then Krishna.
  axis=Vector((0,0,1)).cross(Vector((-.65,-.75,0))).normalized();spin_world(r,'neck',axis,math.radians(-3.5*reach));spin_world(r,'head',axis,math.radians(1.0*reach-2.0*(1-reach)));spin_world(r,'head',Vector((0,0,1)),math.radians(3.5*(1-reach)))
  S={sd:r.pose.bones[sd+'-upper_arm'].head.copy()for sd in 'lr'}
  # Actual selected tail point follows native forearm and existing yarn key.
  disp=F.to_3x3()@(self.taildir*(.005*pull-.0025*settle)*self.tailweight);Hl=F@self.Hl;Hl.translation+=disp;Hr=F@self.Hr
  Lrest=self.Hl.copy();Lrest.translation+=self.taildir*.065+Vector((.024,-.014,.012));Lrest=shifted(Lrest,Vector((0,0,0)),10,Vector((0,0,1)));Rrest=self.Hr.copy();Rrest.translation+=Vector((.018,.012,-.010));Rrest=shifted(Rrest,Vector((0,0,0)),0,Vector((0,0,1)))
  Hleft=mlerp(Lrest,Hl,smooth(0.,.72,uL));Hleft.translation=Hl.translation+F.to_3x3()@self.taildir*(.065*(1-uL))+Vector((.024,-.014,.012))*(1-smooth(.25,.75,uL));Hleft.translation+=F.to_3x3()@self.taildir*(.003*pulse(3.60,3.84,4.28,4.60,t));Hright=mlerp(Rrest,Hr,uR);Hright.translation+=Vector((.008,.005,-.003))*math.sin(math.pi*uR)+Vector((0,-.0005,-.002))*(pulse(4.63,4.79,4.91,5.04,t)+pulse(1.02,1.12,1.19,1.32,t))
  # Only a non-contact ready/withdrawal pose may step toward shoulder if
  # target exceeds native reach. Never scale forearm/hand or clamp held wrist.
  for sd,H,u in [('l',Hleft,uL),('r',Hright,uR)]:
   d=H.translation-S[sd];mx=r.data.bones[sd+'-upper_arm'].length+r.data.bones[sd+'-forearm'].length-.004
   if d.length>mx and u<.98:H.translation=S[sd]+d.normalized()*mx
  Mright=arm_target(r,'r',self.stage_orig,Hright,swivel=self.Rpole-10*(1-uR),shoulder=S['r']);Mleft=arm_target(r,'l',self.stage_orig,Hleft,swivel=self.Lpole-35*(1-uL),shoulder=S['l']);
  # Relax the wrist during non-contact motion while preserving the exact held pose.
  for sd,H,M,u in [('l',Hleft,Mleft,uL),('r',Hright,Mright,uR)]:
   d=(M[sd+'-hand'].translation-M[sd+'-forearm'].translation).normalized();v=H.to_quaternion()@Vector((0,1,0));ang=v.angle(d);correct=max(0,ang-math.radians(50))*(1-u);q=Quaternion(v.cross(d).normalized(),correct)@H.to_quaternion();A=q.to_matrix().to_4x4();A.translation=H.translation;H= A;N=arm_target(r,sd,self.stage_orig,H,swivel=self.Lpole-35*(1-u) if sd=='l' else self.Rpole-10*(1-u),shoulder=S[sd]);
   if sd=='l':Hleft=H;Mleft=N
   else:Hright=H;Mright=N
  alph=[a*(1-close)+b*close for a,b in zip(self.relax,self.pinch)];Mleft.update(natural_fk(r,'l',Hleft,alph))
  # Right support releases from actual palm/finger shape toward native rest.
  # Relative native finger rotations, no all-digits single fist.
  for fi in range(1,6):
   for j in range(1,4):
    n=f'r-finger-{fi}-{j}';pn=r.data.bones[n].parent.name;rel=self.orig[pn].inverted()@self.orig[n];neutral=r.data.bones[pn].matrix_local.inverted()@r.data.bones[n].matrix_local;Q=rel.to_quaternion().slerp(neutral.to_quaternion(),.10*(1-uR));L=Q.to_matrix().to_4x4();L.translation=rel.translation;Mright[n]=Mright[pn]@L
  apply_absolute(r,{**Mleft,**Mright})
  # Existing authored facial shape controls only, soft age-appropriate gaze
  # and blink response. No voice/text or character redesign.
  blink=max(math.exp(-((t-.48)/.07)**2),math.exp(-((t-3.24)/.08)**2),math.exp(-((t-5.28)/.075)**2));worry=.16*close;warm=.22*pulse(3.84,4.42,5.5,6.1,t)
  for ob in (self.body,self.proxy):
   if not ob.data.shape_keys:continue
   k=ob.data.shape_keys.key_blocks
   for key in k:
    if key.name!='Basis':key.value=0.
   for n,x in [('Natural eyelid blink',blink),('Worried quiet expression',worry),('Warm reassurance expression',warm)]:
    if k.get(n):k[n].value=x
  bpy.context.view_layer.update();return {'frame':f,'time':t,'support':uR,'pinch':close,'reach':uL,'lean':tilt,'pull':pull,'settle':settle,'tail_goal':list(F@self.goal+disp),'wrist_angles':{sd:math.degrees((r.pose.bones[sd+'-forearm'].tail-r.pose.bones[sd+'-forearm'].head).angle(r.pose.bones[sd+'-hand'].tail-r.pose.bones[sd+'-hand'].head))for sd in 'lr'}}
