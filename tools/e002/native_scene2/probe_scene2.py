import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;s.frame_set(15);bpy.context.view_layer.update()
kr=bpy.data.objects['Krishna actual source native rig'];er=bpy.data.objects['Lakshmi armature'];hero=bpy.data.objects['E002 / 008 • animated geometry'];elder=bpy.data.objects['Lakshmi unique elderly female body'];cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];shirt=bpy.data.objects['Lakshmi connected fitted blouse']
K0=capture(kr);kb=basis_capture(kr);E0=capture(er);eb=basis_capture(er)
names={g.index:g.name for g in hero.vertex_groups}
def ids(tags,threshold=.4):return np.array([v.index for v in hero.data.vertices if any(names[g.group].startswith(tags) and g.weight>threshold for g in v.groups)],dtype=np.int32)
print('NAMES',list(names.values())[:70],flush=True)
v,f=mesh(hero)
hids={sd:ids((sd+'Hand',sd+'Digit','01 krishna / '+sd+'Hand','01 krishna / '+sd+'Digit'))for sd in ('Near','Far')}
coreids=ids(('Pelvis','Chest','Neck','Head','NearThigh','FarThigh','01 krishna / Pelvis','01 krishna / Chest','01 krishna / Neck','01 krishna / Head','01 krishna / NearThigh','01 krishna / FarThigh'))
print('IDS',[(k,len(v))for k,v in hids.items()],len(coreids),flush=True)
# All holder BVHs evaluated in immutable source stance.
others=[bvh(*mesh(o))for o in [elder,cloth,shirt]]
w0=K0['FarHand'].translation.copy();q0=K0['FarHand'].to_quaternion();rows=[]
def surface_ok():
 v,f=mesh(hero);allb=bvh(v,f);a=sum(len(allb.overlap(b))for b in others)
 fs={sd:f[np.all(np.isin(f,hids[sd]),axis=1)]for sd in hids};cf=f[np.all(np.isin(f,coreids),axis=1)]
 if min(len(cf),len(fs['Far']),len(fs['Near']))<1:return a,None,None
 far=bvh(v,fs['Far']);near=bvh(v,fs['Near']);c=bvh(v,cf)
 return a,len(far.overlap(c)),len(far.overlap(near))
# Preserve finger pose, genuine native wrist and shoulder solution. Try palm facing partly up/own face.
for delta in [(.015,-.055,.105),(.035,-.085,.15),(.06,-.11,.17),(.0,-.11,.18),(.04,-.09,.11)]:
 for bend in [15,35,55]:
  for roll in [-55,-100,-150]:
   restore(kr,kb)
   q=(Quaternion(Vector((1,0,0)),math.radians(-bend))@q0@Quaternion(Vector((0,1,0)),math.radians(roll))).normalized()
   H=q.to_matrix().to_4x4();H.translation=w0+Vector(delta);A=solve_arm(kr,'Far',H,K0,limit=50)
   if not A:continue
   apply_absolute(kr,A[0]);a,c,h=surface_ok()
   rows.append({'delta':delta,'bend':bend,'roll':roll,'actor':a,'core':c,'hands':h,'angle':A[1],'wrist':[float(x)for x in H.translation],'q':list(H.to_quaternion())})
   print('POSE',rows[-1],flush=True)
valid=[r for r in rows if r['actor']==0 and r['core']==0 and r['hands']==0]
(P/'hand_compare_probe.json').write_text(json.dumps({'rows':rows,'valid':valid},indent=2))
print('VALID',len(valid),flush=True)
