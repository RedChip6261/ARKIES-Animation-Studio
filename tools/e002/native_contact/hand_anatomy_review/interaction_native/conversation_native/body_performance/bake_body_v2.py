"""Actual native armature actor blocking. Exact facial and audio action retained.
Analytic 2-bone elbow solve with contact anchors at supporting hand / lap.
Intentional asymmetric beats, not oscillation. Only new pose action copies."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Quaternion
P=Path(__file__).resolve().parent;s=bpy.context.scene
E=bpy.data.objects['Lakshmi armature'];H=bpy.data.objects['Krishna actual source native rig']
# get per-frame original local and global matrices, never touch original data.
frames=[1,14,28,50,72,88,108,128,129,146,155,176,191,192,207,216]
base={}
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update()
 base[f]={r.name:{b.name:(b.matrix_basis.copy(),b.matrix.copy(),b.head.copy(),b.tail.copy()) for b in r.pose.bones}for r in(E,H)}
edit_names={E.name:['spine-2','spine-1','l-upper_arm','l-forearm','l-hand','r-upper_arm','r-forearm','r-hand'],H.name:['Chest','NearUpperArm','NearForearm','NearHand','FarUpperArm','FarForearm','FarHand']}
for r in(E,H):
 a=r.animation_data.action;a.use_fake_user=True;r.animation_data.action=a.copy();r.animation_data.action.name=a.name+' | body performance candidate'
 # Remove only edited channels; face, head and finger channels remain exact.
 for fc in list(r.animation_data.action.fcurves):
  if any(fc.data_path.startswith('pose.bones["'+n+'"].')for n in edit_names[r.name]):r.animation_data.action.fcurves.remove(fc)
def V(x):return Vector(x)
def curve(keys,f):
 for (fa,va),(fb,vb) in zip(keys,keys[1:]):
  if fa<=f<=fb:
   t=(f-fa)/(fb-fa);t=t*t*(3-2*t)
   return tuple(a+(b-a)*t for a,b in zip(va,vb))
 return keys[0][1] if f<keys[0][0]else keys[-1][1]
def current(r,n,old,changed):
 if n in changed:return changed[n]
 b=r.pose.bones[n]
 if not b.parent:return old[n][1].copy()
 par=b.parent.name
 return current(r,par,old,changed)@old[par][1].inverted()@old[n][1]
def aim(r,n,newtail,old,ch):
 m=current(r,n,old,ch);head=m.translation;tail=m@V((0,r.data.bones[n].length,0))
 q=(tail-head).normalized().rotation_difference((newtail-head).normalized());mm=q.to_matrix().to_4x4()@m;mm.translation=head;ch[n]=mm
def rotate(r,n,axis,deg,old,ch):
 m=current(r,n,old,ch);q=Quaternion(V(axis),math.radians(deg));mm=q.to_matrix().to_4x4()@m;mm.translation=m.translation;ch[n]=mm
def two(r,names,target,old,ch,twist=0):
 U,F,W=names;m=current(r,U,old,ch);A=m.translation;d=target-A;dist=d.length;u=d.normalized()
 # Lengths taken from exact source posed head/tail distance, not guessed.
 l1=(old[U][3]-old[U][2]).length;l2=(old[F][3]-old[F][2]).length
 if not abs(l1-l2)<dist<l1+l2:raise ValueError((r.name,names,dist,l1,l2))
 p=old[F][2]-A;p-=u*p.dot(u)
 if p.length<1e-6:p=u.cross(V((0,0,1)))
 p.normalize();x=(l1*l1-l2*l2+dist*dist)/(2*dist);h=math.sqrt(max(0,l1*l1-x*x));elbow=A+u*x+p*h
 aim(r,U,elbow,old,ch);aim(r,F,target,old,ch)
 m=old[W][1].copy()
 if twist:m=Quaternion(V((0,1,0)),math.radians(twist)).to_matrix().to_4x4()@m
 # Keep orientation but attach wrist at evaluated native forearm endpoint.
 end=current(r,F,old,ch)@V((0,r.data.bones[F].length,0));m.translation=end;ch[W]=m
 return (end-target).length
def apply(r,old,ch,f):
 for n,m in ch.items():
  b=r.pose.bones[n];par=b.parent
  b.matrix_basis=b.bone.convert_local_to_pose(m,b.bone.matrix_local,parent_matrix=current(r,par.name,old,ch),parent_matrix_local=par.bone.matrix_local,invert=True) if par else b.bone.convert_local_to_pose(m,b.bone.matrix_local,invert=True)
  for prop in ('location','rotation_quaternion','scale'):b.keyframe_insert(prop,frame=f)
# Source D01 .733..4.237s, D02 5.433..7.902s.
# Ammamma's free left hand rises on concerned question, settles as Krishna answers.
# Right support hand and Krishna far wrist remain linked (baseline relative geometry).
# Krishna near hand stays planted on lap; torso reacts to D01 then leans/collapses slightly on reply.
# Motion scale starts modest (~5-9cm) with exact elbow/wrist continuity.
elder_keys=[(1,(.035,-.045,-.070, -5)),(14,(.035,-.045,-.070,-5)),(28,(.018,-.025,-.035,-3)),(50,(-.006,-.012,.010,2)),(72,(-.015,-.020,.020,4)),(91,(.001,-.018,-.010,1)),(108,(.020,-.038,-.045,-3)),(128,(.025,-.041,-.050,-4)),(155,(.028,-.044,-.052,-4)),(191,(.028,-.044,-.052,-4)),(207,(.025,-.041,-.045,-3)),(216,(.023,-.037,-.040,-2))]
elder_spine=[(1,(0.,0.)),(25,(.35,-.35)),(48,(.8,-.7)),(76,(1.1,-.9)),(103,(.7,-.45)),(128,(.3,-.25)),(156,(.5,-.38)),(190,(.7,-.45)),(205,(.35,-.2)),(216,(.25,-.12))]
hero_spine=[(1,(0.,0.)),(36,(-.3,.35)),(81,(-.65,.55)),(113,(-1.,.8)),(129,(-.35,.5)),(148,(.15,-.4)),(178,(-1.15,.4)),(192,(-1.35,.6)),(216,(-.65,.3))]
# Small shared support shift (preserves relative wrist position, yarn alignment)
support_keys=[(1,(0,0,0)),(96,(0,0,0)),(128,(0,0,0)),(150,(.002,-.003,.003)),(176,(0,0,0)),(192,(0,0,0)),(216,(0,0,0))]
rows=[]
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update()
 for r in(E,H):
  for n,(m,_,_,_) in base[f][r.name].items():r.pose.bones[n].matrix_basis=m
 bpy.context.view_layer.update()
 eo,ho=base[f][E.name],base[f][H.name]
 ec={};hc={}
 a,b=curve(elder_spine,f);rotate(E,'spine-2',(0,1,0),a,eo,ec);rotate(E,'spine-1',(1,0,0),b,eo,ec)
 c,d=curve(hero_spine,f);rotate(H,'Chest',(0,1,0),c,ho,hc);rotate(H,'Chest',(1,0,0),d,ho,hc)
 v=curve(elder_keys,f);sft=V(curve(support_keys,f))
 errs=[]
 errs.append(two(E,('l-upper_arm','l-forearm','l-hand'),eo['l-hand'][2]+V(v[:3]),eo,ec,v[3]))
 errs.append(two(E,('r-upper_arm','r-forearm','r-hand'),eo['r-hand'][2]+sft,eo,ec))
 errs.append(two(H,('NearUpperArm','NearForearm','NearHand'),ho['NearHand'][2],ho,hc))
 errs.append(two(H,('FarUpperArm','FarForearm','FarHand'),ho['FarHand'][2]+sft,ho,hc))
 apply(E,eo,ec,f);apply(H,ho,hc,f);bpy.context.view_layer.update()
 print('POSE',f,'err',max(errs),flush=True)
 gap=(E.pose.bones['head'].head-E.pose.bones['neck'].tail).length*1000
 rows.append({'frame':f,'max_ik_error_mm':1000*max(errs),'head_gap_mm':gap,'elder_gesture_delta_mm':list(V(v[:3])*1000),'support_delta_mm':list(sft*1000),'elder_spine_deg':[a,b],'hero_spine_deg':[c,d]})
for r in(E,H):
 for fc in r.animation_data.action.fcurves:
  if any(fc.data_path.startswith('pose.bones["'+n+'"].')for n in edit_names[r.name]):
   for kp in fc.keyframe_points:kp.interpolation='BEZIER';kp.handle_left_type='AUTO_CLAMPED';kp.handle_right_type='AUTO_CLAMPED'
(P/'body_motion_authoring_v2.json').write_text(json.dumps(rows,indent=2));s.frame_set(88);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Body_Acting_V2_Candidate.blend'))
print('BODY_AUTHOR_DONE',max(x['max_ik_error_mm']for x in rows),max(x['head_gap_mm']for x in rows),flush=True)
