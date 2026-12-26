"""Independent native cup exchange and isolated sip diagnostic; not editorial insertion."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cup=bpy.data.objects['Buttermilk cup'];milk=bpy.data.objects['Buttermilk inside cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];A=json.load(open('handoff_rigid_candidate.json'));B=json.load(open('sip_pose_candidate.json'));G=json.load(open('palmar_grip_candidates.json'));EG=Matrix(G['elder_l_cup'][0]['matrix']);KG=Matrix(G['krishna_far_cup'][1]['matrix']);C=Matrix(A['cup']);S=Matrix(B['cup'])@Quaternion(Vector((0,0,1)),math.radians(B['az']-A['hero_az'])).to_matrix().to_4x4();E0=capture(r);K0=capture(kr);eb=basis_capture(r);kb=basis_capture(kr);pot0=pot.matrix_world.copy();lip0=lip.matrix_world.copy();F=Vector(B['mouth_forward']);F.z=0;F.normalize()
# Preserve all approved actions, including thread and yarn. New action stays separate.
for o in [r,kr,hero.data.shape_keys]:
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True;o.animation_data_clear()
for o in [cup,milk,pot,lip]:
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True;o.animation_data_clear()
restore(r,eb);restore(kr,kb)
# Body and garment remain exactly same source; source yarn static state frozen from checkpoint.
# Fixed relative cup grips. Rotation about circular cup axis retained during transfer.
def sm(a,b,t):u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def trans(M,vec):T=M.copy();T.translation+=Vector(vec);return T
def free(rig,sd,H,orig,lim=40):
 a=solve_arm(rig,sd,H,orig,limit=lim)
 if a:return a
 # Free wrist orientation only can be redirected toward forearm; object-held poses cannot drift.
 e=sd in 'lr';up=sd+'-upper_arm'if e else sd+'UpperArm';fo=sd+'-forearm'if e else sd+'Forearm';hand=sd+'-hand'if e else sd+'Hand';S=rig.pose.bones[up].head.copy();W=H.translation.copy();d=W-S;mx=rig.data.bones[up].length+rig.data.bones[fo].length-.008
 if d.length>mx:W=S+d.normalized()*mx
 Q=H.to_quaternion();y=Q@Vector((0,1,0));want=(W-orig[fo].translation).normalized();R=y.rotation_difference(want)
 for u in [.2,.4,.6,.8,1.]:
  q=Quaternion().slerp(R,u)@Q;J=q.to_matrix().to_4x4();J.translation=W;a=solve_arm(rig,sd,J,orig,limit=lim)
  if a:return a
 raise ValueError(f'free arm {sd} unreachable')
# Start with cup slightly toward Ammamma, then exchange. Ending actor holds cup on visible palm.
Start=C.copy();End=Matrix(json.load(open('handoff_cup_end_candidate.json'))['cup']);idle=Matrix(json.load(open('fill_pose_hero_rest_clean.json'))['H_k_rest']);R0=json.load(open('release_open_candidate.json'));release_mid=Matrix(R0['mid1']);
# Native finger opening from actual held local rotations toward neutral rest.
def open_digits(targets,amount):
 for j in range(1,6):
  for k in range(1,4):
   n=f'l-finger-{j}-{k}';pa=r.data.bones[n].parent.name;old=E0[pa].inverted()@E0[n];rest=r.data.bones[pa].matrix_local.inverted()@r.data.bones[n].matrix_local;u=min(1,amount*(1.25 if j==1 else 1.0));D=old.to_quaternion().slerp(rest.to_quaternion(),u).to_matrix().to_4x4();D.translation=old.translation;targets[n]=targets[pa]@D
 return targets
# Local liquid mesh remains in gravity-horizontal plane inside tapered clay cup.
origmilk=[a.co.copy()for a in milk.data.vertices];milk.shape_key_add(name='Basis')
inner_z=[.006,.012,.018,.04,.069,.086,.094];inner_r=[.021,.025,.030,.036,.042,.041,.043]
def ir(z):
 for i in range(len(inner_z)-1):
  if inner_z[i]<=z<=inner_z[i+1]:
   u=(z-inner_z[i])/(inner_z[i+1]-inner_z[i]);return inner_r[i]*(1-u)+inner_r[i+1]*u
 return 0
def fluid_surface(CM,t,f):
 q=CM.to_quaternion();qinv=q.inverted();u=qinv@Vector((1,0,0));v=qinv@Vector((0,1,0));tilt=math.acos(max(-1,min(1,(q@Vector((0,0,1))).z)));h=.060-.022*min(1,tilt/math.radians(42))-.008*sm(85,101,t);center=Vector((0,0,h));key=milk.shape_key_add(name=f'Stable liquid plane {f:03d}')
 for i,a in enumerate(origmilk):
  rad=math.hypot(a.x,a.y);ang=math.atan2(a.y,a.x);d=u*math.cos(ang)+v*math.sin(ang);lo=0;hi=.095
  for k in range(20):
   x=(lo+hi)*.5;p=center+d*x
   if math.hypot(p.x,p.y)<=ir(p.z):lo=x
   else:hi=x
  key.data[i].co=center+d*lo*min(1,rad/.04295447)
 key.value=0;key.keyframe_insert('value',frame=f-1);key.value=1;key.keyframe_insert('value',frame=f);key.value=0;key.keyframe_insert('value',frame=f+1)

frames=144;rows=[]
hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update()
for f in range(1,frames+1):
 restore(r,eb);restore(kr,kb);t=f-1
 # Keep head and feet anchored to verified stage. Small native reaction motion only when not sipping.
 yaw=math.radians(1.6*sm(0,20,t)*(1-sm(50,72,t)));spin_world(kr,'Head',Vector((0,0,1)),yaw)
 spin_world(r,'head',Vector((0,0,1)),math.radians(1.3*sm(0,25,t)*(1-sm(42,70,t))))
 if t<24:CM=lerp_matrix(Start,C,sm(0,24,t))
 elif t<51:CM=C.copy()
 elif t<85:
  u=sm(51,85,t);CM=lerp_matrix(C,S,u);CM.translation+=F*(.043*4*u*(1-u))
 elif t<103:CM=S.copy()
 elif t<142:
  u=sm(103,142,t);CM=lerp_matrix(S,End,u);CM.translation+=Vector((-.045,-.065,0))*(4*u*(1-u))
 else:CM=End.copy()
 HL=grip_hand(CM,EG,A['elder_az']);HK=grip_hand(CM,KG,A['hero_az'])
 if t<35:
  EL=solve_arm(r,'l',HL,E0,limit=42)
  if not EL:raise ValueError(f'elder held {f}')
 elif t<50:
  u=sm(35,50,t);H=lerp_matrix(grip_hand(C,EG,A['elder_az']),release_mid,u);EL=solve_arm(r,'l',H,E0,limit=46)
  if not EL:raise ValueError(f'elder release {f}')
  open_digits(EL[0],min(1,u*1.8))
 elif t<83:
  EL=solve_arm(r,'l',release_mid,E0,limit=46);open_digits(EL[0],1)
 elif t<101:
  u=sm(83,101,t);H=lerp_matrix(release_mid,E0['l-hand'],u);EL=free(r,'l',H,E0,lim=46);open_digits(EL[0],1-u)
 else:EL=free(r,'l',E0['l-hand'],E0,lim=42)
 if t<24:
  # Reach around the vessel from outside; no palm teleportation.
  away=(HK.translation-(CM.translation+Vector((0,0,.045)))).normalized();near=trans(HK,away*.095)
  if t<15:H=lerp_matrix(idle,near,sm(0,15,t))
  else:H=lerp_matrix(near,HK,sm(15,24,t))
  KL=free(kr,'Far',H,K0,lim=48)
 else:
  KL=solve_arm(kr,'Far',HK,K0,limit=52)
  if not KL:raise ValueError(f'Krishna held {f}')
 apply_absolute(r,EL[0]);apply_absolute(kr,KL[0]);cup.matrix_world=CM;milk.matrix_world=CM;pot.matrix_world=pot0;lip.matrix_world=lip0
 # Cup's milk surface during sip: level relative to gravity by local tilt correction; lower progressively as he drinks.
 # Existing disk is retained but scales down slightly and shifts in cup space, bounded within rim.
 milk.matrix_world=CM;milk.scale=(1,1,1);fluid_surface(CM,t,f)
 # All native transforms keyed at each 24fps frame.
 for rig in [r,kr]:
  for b in rig.pose.bones:
   b.rotation_mode='QUATERNION';b.keyframe_insert(data_path='location',frame=f);b.keyframe_insert(data_path='rotation_quaternion',frame=f);b.keyframe_insert(data_path='scale',frame=f)
 for o in [cup,milk]:
  o.rotation_mode='QUATERNION';o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_quaternion',frame=f);o.keyframe_insert(data_path='scale',frame=f)
 rows.append({'frame':f,'elder_holds':t<35,'hero_holds':t>=24,'sip':85<=t<103,'cup':[list(a)for a in CM],'elder_wrist':EL[1],'hero_wrist':KL[1]});print('FRAME',f,round(EL[1],1),round(KL[1],1),flush=True)
for rig,n in [(r,'E002 isolated cup exchange • APPROVAL CANDIDATE'),(kr,'E002 isolated cup exchange & sip • APPROVAL CANDIDATE')]:rig.animation_data.action.name=n
for o in [r,kr,cup,milk]:
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
for o in s.objects:o.hide_viewport=hidden[o.name]
bpy.context.view_layer.update()
s.frame_start=1;s.frame_end=frames;s.render.fps=24;s.render.fps_base=1;s.frame_set(1);bpy.context.view_layer.update();s['review_scope']='Isolated handoff and sip proof, not story insertion: canonical S2 handoff preserved and S3 waits without sip.'
json.dump(rows,open('handoff_sip_timeline.json','w'),indent=2);bpy.ops.wm.save_as_mainfile(filepath=str(Path('E002_Cup_Handoff_Sip_V2_Review.blend').resolve()),compress=True)
