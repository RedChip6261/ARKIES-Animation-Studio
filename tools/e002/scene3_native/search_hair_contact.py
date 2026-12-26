import bpy,sys,numpy as np,math,json,time
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
from native_krishna import get_components
s=bpy.context.scene;s.frame_set(198);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];e=bpy.data.objects['Lakshmi unique elderly female body'];h=next(o for o in s.objects if o.name.endswith('animated geometry'));pr=next(o for o in s.objects if o.name.startswith('Lakshmi master collision'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];orig=capture(r);basis=basis_capture(r);hv,hf=mesh(h);hb=bvh(hv,hf);hc=get_components(h,'01 krishna / portrait');hi=np.concatenate(hc[7:]);hairf=hf[np.all(np.isin(hf,hi),axis=1)];hair=bvh(hv,hairf)
names={g.index:g.name for g in e.vertex_groups};rids=np.array([v.index for v in e.data.vertices if any(names[g.group].startswith(('r-hand','r-finger-'))and g.weight>.45 for g in v.groups)]); torsoids=np.array([v.index for v in e.data.vertices if any(names[g.group].startswith(('pelvis','spine-','neck','head','l-thigh','r-thigh'))and g.weight>.5 for g in v.groups)])
# deterministic actual geometry search around right-side hair, with wrist fixed-length IK.
res=[];poses=[];oldq=orig['r-hand'].to_quaternion();Y=oldq@Vector((0,1,0));t0=time.monotonic()
for z in (1.30,1.33,1.36):
 for y in (-.18,-.125,-.07):
  for x in (-.09,-.12,-.15):
   d=Vector((-1,0,.17)).normalized();qbase=Y.rotation_difference(d)@oldq
   for roll in (-60,0,60):
    restore(r,basis);q=Quaternion(d,math.radians(roll))@qbase;H=q.to_matrix().to_4x4();H.translation=Vector((x,y,z));out=solve_arm(r,'r',H,orig,limit=58)
    if not out:continue
    apply_absolute(r,out[0]);v,f=mesh(e);rf=f[np.all(np.isin(f,rids),axis=1)];tf=f[np.all(np.isin(f,torsoids),axis=1)];eb=bvh(v,f);rb=bvh(v,rf);tb=bvh(v,tf);actor=len(eb.overlap(hb));selftorso=len(rb.overlap(tb));gap=min((hair.find_nearest(Vector(v[i]))[3] for i in rids if hair.find_nearest(Vector(v[i]))[0] is not None),default=10.)
    qd={'xyz':[x,y,z],'roll':roll,'wrist_deg':out[1],'actor':actor,'hand_to_torso':selftorso,'hair_gap_mm':gap*1000};res.append(qd);poses.append(out[0]);
    if not actor and not selftorso and gap<.012:print('HAIR_CANDIDATE',qd,flush=True)
# Candidate geometry garment/skin actual checks only for best 8 collision-free hand poses.
order=sorted(range(len(res)),key=lambda i:(res[i]['actor']+res[i]['hand_to_torso'],res[i]['hair_gap_mm']))[:8]
for i in order:
 restore(r,basis);apply_absolute(r,poses[i]);pv,pf=mesh(pr);sv,sf=mesh(shirt);cv,cf=mesh(cloth);sb=bvh(sv,sf);cb=bvh(cv,cf);skin=bvh(pv,pf);res[i].update({'shirt_skin':len(sb.overlap(skin)),'pallu_skin':len(cb.overlap(skin)),'shirt_hero':len(sb.overlap(hb)),'pallu_hero':len(cb.overlap(hb)),'pose_matrices':{n:[list(x)for x in m]for n,m in poses[i].items()}});print('HAIR_CLOTH',res[i],flush=True)
(P/'hair_contact_search.json').write_text(json.dumps({'samples':len(res),'best':[res[i]for i in order],'elapsed':time.monotonic()-t0},indent=2));print('HAIR_DONE',len(res),flush=True)
