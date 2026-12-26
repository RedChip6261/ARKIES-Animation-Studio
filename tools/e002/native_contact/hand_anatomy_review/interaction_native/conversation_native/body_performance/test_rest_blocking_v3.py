"""Scene-appropriate opening D01/D02 rest-pose static trial.
Use actual approved rigs, no inherited palm-offer, no geometry replacement.
Test candidate wrist targets and hand/leg/cloth collision in a single view."""
import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;s=bpy.context.scene
E=bpy.data.objects['Lakshmi armature'];H=bpy.data.objects['Krishna actual source native rig']
# exact solver primitives, not execution of bake script.
txt=(P/'bake_body_v2.py').read_text();primitives=txt[txt.index('def V('):txt.index('# Source D01')].replace('def two(r,names,target,old,ch,twist=0):','def two(r,names,target,old,ch,twist=0,pole=None):').replace('p=old[F][2]-A','p=(old[F][2] if pole is None else V(pole))-A');exec(primitives)
# evaluated collision helpers.
exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
s.frame_set(15);bpy.context.view_layer.update()
base={r.name:{b.name:(b.matrix_basis.copy(),b.matrix.copy(),b.head.copy(),b.tail.copy()) for b in r.pose.bones}for r in(E,H)}
for r0 in(E,H):
 if r0.animation_data:r0.animation_data.action=None
eo,ho=base[E.name],base[H.name]
def restore():
 for rig in(E,H):
  for n,(m,*_)in base[rig.name].items():rig.pose.bones[n].matrix_basis=m
 bpy.context.view_layer.update()
def mapply(r0,old,ch):
 for n,m in ch.items():
  b=r0.pose.bones[n];par=b.parent
  b.matrix_basis=b.bone.convert_local_to_pose(m,b.bone.matrix_local,parent_matrix=current(r0,par.name,old,ch),parent_matrix_local=par.bone.matrix_local,invert=True) if par else b.bone.convert_local_to_pose(m,b.bone.matrix_local,invert=True)
def orient(rig,old,ch,hand,desired_fwd,desired_width=None,old_width=None):
 m=ch[hand].copy();old_y=(m.to_3x3()@V((0,1,0))).normalized();fy=V(desired_fwd).normalized()
 if desired_width is None:q=old_y.rotation_difference(fy);R=q.to_matrix()
 else:
  ox=V(old_width);ox-=old_y*ox.dot(old_y);ox.normalize();oz=ox.cross(old_y).normalized()
  tx=V(desired_width);tx-=fy*tx.dot(fy);tx.normalize();tz=tx.cross(fy).normalized()
  R=Matrix((tx,fy,tz)).transposed()@Matrix((ox,old_y,oz)).transposed().inverted()
 mm=R.to_4x4()@m;mm.translation=m.translation;ch[hand]=mm
 # pronation spread through forearm (rotate roll around live longitudinal axis,
 # preserving elbow/wrist endpoint) to keep wrist from being twisted by itself.
 fore=rig.pose.bones[hand].parent.name;fm=ch[fore].copy();axis=(fm.to_3x3()@V((0,1,0))).normalized()
 # Align wrist local side to forearm local side on plane normal to forearm.
 fs=(fm.to_3x3()@V((1,0,0)));hs=(mm.to_3x3()@V((1,0,0)))
 fs-=axis*fs.dot(axis);hs-=axis*hs.dot(axis)
 if fs.length>1e-4 and hs.length>1e-4:
  fs.normalize();hs.normalize();angle=math.atan2(axis.dot(fs.cross(hs)),fs.dot(hs))
  angle=max(-math.radians(70),min(math.radians(70),angle*.72));q=Quaternion(axis,angle);m2=q.to_matrix().to_4x4()@fm;m2.translation=fm.translation;ch[fore]=m2
 return math.degrees(fy.angle((ch[fore].to_3x3()@V((0,1,0))).normalized()))
# Geometry-level separate hero hand vs legs/torso; preserve exact attached digits and proximal wrist.
hero_names={g.index:g.name for g in hero.vertex_groups}
def hids(prefixes,threshold=.50):
 return [v.index for v in hero.data.vertices if any(hero_names[g.group].startswith(prefixes)and g.weight>threshold for g in v.groups)]
farids=hids(('FarHand','FarDigit'));legids=hids(('FarThigh','FarShin','Pelvis'));coreids=hids(('Chest','Pelvis','FarThigh','NearThigh','FarShin','NearShin'))
oldwidth=ho['FarDigit3_0'][2]-ho['FarDigit0_0'][2]
def herocontact():
 kv,kf=mesh(hero);hf=kf[np.all(np.isin(kf,farids),axis=1)];lf=kf[np.all(np.isin(kf,legids),axis=1)];cf=kf[np.all(np.isin(kf,coreids),axis=1)]
 hb=bvh(kv,hf);lb=bvh(kv,lf);cb=bvh(kv,cf)
 return {'hero_hand_to_core':len(hb.overlap(cb)),'hero_hand_to_far_leg':len(hb.overlap(lb)),'hero_hand_far_leg_min_gap_mm':1000*min(lb.find_nearest(kv[k].tolist())[3]for k in farids)}
rows=[];poses=[]
# Each high target is advisory until evaluated. Avoid a forced hand-to-actor overlap and cloth.
ht=[(-.41,-.25,.707),(-.41,-.25,.710)]
et=[((-.08,-.255,.82),(-.077,-.107,.940)),((-.08,-.255,.82),(-.065,-.105,.945)),((-.08,-.255,.82),(-.12,-.10,.95)),((-.09,-.235,.81),(-.077,-.107,.940))]
for i,hp in enumerate(ht):
 for j,(ep,elpole) in enumerate(et):
  restore()
  hc={};ec={}
  try:
   two(H,('FarUpperArm','FarForearm','FarHand'),V(hp),ho,hc,pole=(-.58,-.03,.82))
   # Left/far hand pronated toward knee; index/thumb inner side, little finger outer.
   ha=orient(H,ho,hc,'FarHand',(-.05,-.94,-.33),(-1,0,0),oldwidth)
   two(E,('r-upper_arm','r-forearm','r-hand'),V(ep),eo,ec,pole=elpole)
   ea=orient(E,eo,ec,'r-hand',(.12,-.15,-.98))
   mapply(H,ho,hc);mapply(E,eo,ec);bpy.context.view_layer.update()
   a=audit();a.update(herocontact());a.update({'id':[i,j],'hero_target':hp,'elder_target':ep,'hero_wrist_bend_deg':ha,'elder_wrist_bend_deg':ea})
   rows.append(a)
   bad=sum(a[k]for k in ('full_actor','elder_interhands','skin_saree','skin_blouse','saree_vs_krishna','blouse_vs_krishna','hero_hand_to_core'))+sum(a['elder_self'].values())+sum(a['elder_hand_to_torso'].values())
   rank=(bad,max(0,ha-50)+max(0,ea-50),abs(a['hero_hand_far_leg_min_gap_mm']-2.))
   poses.append((rank,i,j,{rig.name:{n:b.matrix_basis.copy()for n,b in rig.pose.bones.items()}for rig in(E,H)}))
   print('REST_TRIAL',i,j,'rank',rank,'actor',a['full_actor'],'skin',a['skin_saree'],'wrist',ha,ea,'gap',a['hero_hand_far_leg_min_gap_mm'],flush=True)
  except Exception as ex:print('REST_FAIL',i,j,str(ex),flush=True)
(P/'rest_blocking_trials_v3.json').write_text(json.dumps(rows,indent=2))
if not poses:raise RuntimeError('No trial evaluated')
rank,i,j,bb=min(poses,key=lambda x:x[0]);print('REST_BEST',rank,i,j,flush=True)
for rig in(E,H):
 for n,m in bb[rig.name].items():rig.pose.bones[n].matrix_basis=m
s.render.use_sequencer=False;s.render.resolution_x=300;s.render.resolution_y=534;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
# Keep original f15 wide camera. Detached rig action only for static proof.
bpy.context.view_layer.update();s.render.filepath=str(P/'Opening_Resting_Pose_Test_V3.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Opening_Resting_Pose_Static_V3_Candidate.blend'))
