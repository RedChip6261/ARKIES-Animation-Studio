import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix,Euler
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;s.frame_set(15);bpy.context.view_layer.update()
r=bpy.data.objects['Lakshmi armature'];hero=bpy.data.objects['E002 / 008 • animated geometry'];elder=bpy.data.objects['Lakshmi unique elderly female body'];cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];shirt=bpy.data.objects['Lakshmi connected fitted blouse'];proxy=bpy.data.objects['Lakshmi master collision reference • full unmasked skin']
E0=capture(r);eb=basis_capture(r);v,f=mesh(elder);ns={g.index:g.name for g in elder.vertex_groups}
def ids(tags,th=.4):return np.array([x.index for x in elder.data.vertices if any(ns[q.group].startswith(tags)and q.weight>th for q in x.groups)],dtype=np.int32)
tipids=ids(('l-finger-2-3',));lh=ids(('l-hand','l-finger-'));rh=ids(('r-hand','r-finger-'));core=ids(('pelvis','spine-','neck','head','l-thigh','r-thigh'))
ff={'l':f[np.all(np.isin(f,lh),axis=1)],'r':f[np.all(np.isin(f,rh),axis=1)],'c':f[np.all(np.isin(f,core),axis=1)]}
hb=bvh(*mesh(hero));H0=E0['l-hand'];q0=H0.to_quaternion();W0=H0.translation;tip=Vector(v[tipids].mean(0));rel=q0.inverted()@(tip-W0)
base=Vector((.535,-.48,.645));Q=Euler((math.radians(-7),0,math.radians(-60))).to_quaternion();front=Q@Vector((0,-1,0));rows=[]
for z in [.14,.20,.26,.31]:
 point=base+Q@Vector((-.138,-.03,z))
 for gap in [.008,.014,.020]:
  tgt=point+front*gap
  for roll in [-45,0,40]:
   restore(r,eb);direction=(tgt-W0).normalized()
   q=((q0@Vector((0,1,0))).rotation_difference(direction)@q0@Quaternion(Vector((0,1,0)),math.radians(roll))).normalized()
   M=q.to_matrix().to_4x4();M.translation=tgt-q@rel
   A=solve_arm(r,'l',M,E0,limit=48)
   if not A:continue
   apply_absolute(r,A[0]);v,f=mesh(elder);cv,cf=mesh(cloth);sv,sf=mesh(shirt);pv,pf=mesh(proxy)
   eb1=bvh(v,f);cb=bvh(cv,cf);sb=bvh(sv,sf);pb=bvh(pv,pf);lb=bvh(v,ff['l']);rb=bvh(v,ff['r']);co=bvh(v,ff['c'])
   row={'z':z,'gap_target':gap,'roll':roll,'target':list(tgt),'point':list(point),'wrist':list(M.translation),'q':list(q),'wrist_deg':A[1],'skin_shirt':len(pb.overlap(sb)),'skin_pallu':len(pb.overlap(cb)),'actor':len(eb1.overlap(hb)),'cloth_hero':len(cb.overlap(hb))+len(sb.overlap(hb)),'hands':len(lb.overlap(rb)),'core':len(lb.overlap(co)),'tip_to_edge_mm':1000*min((Vector(p)-point).length for p in v[tipids])}
   rows.append(row);print('FRAME_CONTACT',row,flush=True)
valid=sorted([x for x in rows if all(x[q]==0 for q in ['skin_shirt','skin_pallu','actor','cloth_hero','hands','core'])],key=lambda x:x['tip_to_edge_mm'])
(P/'portrait_contact_probe.json').write_text(json.dumps({'rows':rows,'valid':valid},indent=2));print('PORTRAIT_VALID',valid[:3],flush=True)
