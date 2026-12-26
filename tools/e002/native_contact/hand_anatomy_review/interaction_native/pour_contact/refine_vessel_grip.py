import bpy,sys,math,json,numpy as np
from mathutils import Vector,Matrix,Quaternion
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();E=bpy.data.objects['Lakshmi armature'];K=bpy.data.objects['Krishna actual source native rig'];eBody=bpy.data.objects['Lakshmi unique elderly female body'];kBody=next(o for o in s.objects if o.name.endswith('animated geometry'));C=bpy.data.objects['Buttermilk cup'];P=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];g=json.load(open('palmar_grip_candidates.json'))
req=[('elder_r_pot',E,eBody,'r',P,lip,0,[1,2,3,4]),('krishna_far_cup',K,kBody,'Far',C,None,0,[4,3,0])]
result={}
for label,r,body,sd,prop,extra,ci,order in req:
 is_e=r==E;hn=sd+'-hand' if is_e else sd+'Hand';basis=basis_capture(r);orig=capture(r);M=orig[hn]@Matrix(g[label][ci]['matrix']);prop.matrix_world=M
 if extra:extra.matrix_world=M
 bpy.context.view_layer.update();pv,pf=mesh(prop);pb=bvh(pv,pf)
 if extra:ev,ef=mesh(extra);pv=np.concatenate([pv,ev]);pf=np.concatenate([pf,ef+len(pv)-len(ev)]);pb=bvh(pv,pf)
 groups={x.index:x.name for x in body.vertex_groups};pref=[f'{sd}-finger-{i}-'for i in range(1,6)] if is_e else [f'{sd}Digit{i}_'for i in range(5)];prefix=pref+[hn];ids=[np.array([v.index for v in body.data.vertices if sum(w.weight for w in v.groups if groups[w.group].startswith(p))>.45],dtype=int) for p in prefix];allids=np.unique(np.concatenate(ids));V,F=mesh(body);f=F[np.any(np.isin(F,allids),axis=1)];selfF=F[np.all(np.isin(F,allids),axis=1)]
 def audit():
  v,_=mesh(body);h=bvh(v,f);selfb=bvh(v,selfF);selfcross=sum(i<j and not set(selfF[i])&set(selfF[j])for i,j in selfb.overlap(selfb));gaps=[min((pb.find_nearest(v[k].tolist())[3],int(k))for k in a)for a in ids];return v,len(pb.overlap(h)),selfcross,gaps
 V,over,sc,gap=audit();print('BASE',label,over,sc,[round(x[0]*1000,1)for x in gap],flush=True);current=basis_capture(r);ref={}
 for digit in order:
  v,o,sc,gap=audit();d,idx=gap[digit];
  if d<.003:continue
  n=f'{sd}-finger-{digit+1}-1'if is_e else f'{sd}Digit{digit}_0';pb0=r.pose.bones[n];O=pb0.matrix.copy();joint=O.translation;X=Vector(v[idx]);nearest=pb.find_nearest(X)[0];A=X-joint;B=nearest-joint
  if A.length<.004 or B.length<.004:continue
  q=A.rotation_difference(B);q=Quaternion().slerp(q,min(1,math.radians(28)/max(1e-6,q.angle)));best=(d,current,None)
  for amt in [.35,.6,.8,1.]:
   restore(r,current);rot=Quaternion().slerp(q,amt);M=rot.to_matrix().to_4x4()@O;M.translation=joint;pb0.matrix=M;bpy.context.view_layer.update();vv,oo,ss,gg=audit();print('TRY',label,digit,amt,oo,ss,round(gg[digit][0]*1000,2),flush=True)
   if not oo and not ss and gg[digit][0]<best[0] and min(x[0]for x in gg)>.00015:best=(gg[digit][0],basis_capture(r),amt)
  current=best[1];restore(r,current);print('KEEP',label,digit,best[2],round(best[0]*1000,2),flush=True)
 V,over,sc,gap=audit();now=capture(r);out={n:[list(row)for row in orig[hn].inverted()@now[n]]for n in now if any(n.startswith(p)for p in pref)};result[label]={'grip_index':ci,'digit_local':out,'overlap':over,'self':sc,'gaps_mm':[x[0]*1000 for x in gap]};restore(r,basis);json.dump(result,open('refined_vessel_grip.json','w'),indent=2);print('FINAL',label,result[label]['gaps_mm'],flush=True)
