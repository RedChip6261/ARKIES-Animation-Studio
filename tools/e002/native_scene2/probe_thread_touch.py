import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;s.frame_set(15);bpy.context.view_layer.update()
kr=bpy.data.objects['Krishna actual source native rig'];hero=bpy.data.objects['E002 / 008 • animated geometry'];elder=bpy.data.objects['Lakshmi unique elderly female body'];cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];shirt=bpy.data.objects['Lakshmi connected fitted blouse']
K0=capture(kr);kb=basis_capture(kr)
R=json.loads((P/'hand_compare_probe.json').read_text())['valid'];r=next(x for x in R if x['delta']==[.06,-.11,.17] and x['bend']==35 and x['roll']==-100)
H=Quaternion(r['q']).to_matrix().to_4x4();H.translation=Vector(r['wrist']);A=solve_arm(kr,'Far',H,K0,limit=50);assert A;apply_absolute(kr,A[0])
K1=capture(kr);kb1=basis_capture(kr)
names={g.index:g.name for g in hero.vertex_groups}
def ids(tags,threshold=.35):return np.array([v.index for v in hero.data.vertices if any(names[g.group].startswith(tags) and g.weight>threshold for g in v.groups)],dtype=np.int32)
V,F=mesh(hero)
groups={k:ids(tags)for k,tags in {'near':('NearHand','NearDigit'),'far':('FarHand','FarDigit','FarForearm'),'core':('Pelvis','Chest','Neck','Head','NearThigh','FarThigh'),'tip':('NearDigit0_2',)}.items()}
fs={k:F[np.all(np.isin(F,ii),axis=1)]for k,ii in groups.items()}
far=bvh(V,fs['far']);core=bvh(V,fs['core']);others=[bvh(*mesh(o))for o in [elder,cloth,shirt]]
tip0=Vector(V[groups['tip']].mean(0));n0=K1['NearHand'];rel=n0.to_quaternion().inverted()@(tip0-n0.translation);w=H.translation.copy();axis=(w-K1['FarForearm'].translation).normalized()
q0=n0.to_quaternion();p0=K1['NearHand'].translation.copy()
rows=[]
# Seek native index reach around actual right wrist; surface sampling never invents a target inside skin.
for offset in [Vector((.07,0,.03)),Vector((.05,-.05,.04)),Vector((.04,.04,.04)),Vector((.03,-.04,.07)),Vector((.07,-.025,-.005)),Vector((.045,0,.06))]:
 point,normal,index,d=far.find_nearest(w+offset)
 if (point-w).length>.075:continue
 for gap in [.004,.009,.016]:
  tgt=point+normal*gap
  for tilt in [0,20,-25]:
   restore(kr,kb1)
   # Aim the hand toward actual contact from its reachable resting side.
   direction=(tgt-p0).normalized();direction.z+=.18;direction.normalize()
   q=( (q0@Vector((0,1,0))).rotation_difference(direction)@q0@Quaternion(Vector((0,1,0)),math.radians(tilt)) ).normalized()
   N=q.to_matrix().to_4x4();N.translation=tgt-q@rel
   sol=solve_arm(kr,'Near',N,K1,limit=53)
   if not sol:continue
   apply_absolute(kr,sol[0]);v,f=mesh(hero);nb=bvh(v,fs['near']);allb=bvh(v,f)
   pairs=len(nb.overlap(far));corep=len(nb.overlap(core));actor=sum(len(allb.overlap(b))for b in others)
   dist=min(far.find_nearest(Vector(x))[3]for x in v[groups['tip']])
   row={'wrist':list(N.translation),'q':list(q),'point':list(point),'target':list(tgt),'gap':dist,'pairs':pairs,'core':corep,'actor':actor,'wrist_deg':sol[1]}
   rows.append(row);print('TOUCH',row,flush=True)
valid=sorted([x for x in rows if x['pairs']==x['core']==x['actor']==0],key=lambda x:x['gap'])
(P/'thread_touch_probe.json').write_text(json.dumps({'far':r,'rows':rows,'valid':valid},indent=2));print('BEST',valid[:3],flush=True)
