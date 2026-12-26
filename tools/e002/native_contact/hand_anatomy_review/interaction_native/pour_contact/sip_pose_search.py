import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);cup=bpy.data.objects['Buttermilk cup'];milk=bpy.data.objects['Buttermilk inside cup'];korig=capture(kr);kbasis=basis_capture(kr);G=json.load(open('palmar_grip_candidates.json'));KG=Matrix(G['krishna_far_cup'][1]['matrix']);V,F=mesh(hero);lipix=np.arange(21716,21861);LF=F[np.all(np.isin(F,lipix),axis=1)];LB=bvh(V,LF);face=V[lipix];center=Vector(face.mean(0));f=center-korig['Head'].translation;f.z=0;f.normalize();far=max(face@np.array(f));near=face[(face@np.array(f))>far-.003];target=Vector(near.mean(0));print('LIP',center[:],target[:],f[:],flush=True)
cv,cf=mesh(cup);M0=cup.matrix_world.copy();local=cv-np.array(M0.translation);rim=np.where(local[:,2]>.090)[0];B0=bvh(*mesh(hero));A0=bvh(*mesh(body));SC=bvh(*mesh(cloth));rank=[]
def mat(x):return [list(y)for y in x]
for da in [-20,-10,0,10,20]:
 D=Quaternion(Vector((0,0,1)),math.radians(da))@f
 for tilt in [10,18,26,34,42]:
  ax=Vector((0,0,1)).cross(-D);Q=Quaternion(ax,math.radians(tilt));Z=Q@Vector((0,0,1));R=(-D+Z*D.dot(Z)).normalized()
  for off in [.001,.003,.005,.007,.010,.014]:
   for dz in [-.01,-.005,0,.005,.01]:
    tgt=target+D*off+Vector((0,0,dz));M=object_from_pose(tgt-Z*.094-R*.051,Q);T=np.array(M@M0.inverted());vv=cv@T[:3,:3].T+T[:3,3];CB=bvh(vv,cf);
    if len(CB.overlap(B0))+len(CB.overlap(A0))+len(CB.overlap(SC)):continue
    gap=min(LB.find_nearest(vv[i].tolist())[3]for i in rim)
    if gap>.012:continue
    for az in range(0,360,30):
     H=grip_hand(M,KG,az);K=solve_arm(kr,'Far',H,korig,limit=50)
     if K:rank.append((K[3]+K[1]*.001+gap*3,M,az,K,H,gap,da,tilt,off,dz))
rank.sort(key=lambda a:a[0]);print('FEASIBLE',len(rank),flush=True);rows=[]
for i,(score,M,az,K,H,gap,da,t,off,dz) in enumerate(rank[:60]):
 restore(kr,kbasis);apply_absolute(kr,K[0]);cup.matrix_world=M;milk.matrix_world=M;bpy.context.view_layer.update();H0=bvh(*mesh(hero));CB=bvh(*mesh(cup));ov={'cup_hero':len(CB.overlap(H0)),'actor':len(A0.overlap(H0)),'cup_elder':len(CB.overlap(A0)),'cup_cloth':len(CB.overlap(SC))};row={'i':i,'score':score,'cup':mat(M),'az':az,'H_k':mat(H),'wrist':K[1],'swivel':K[2],'mouth_rim_gap_mm':gap*1000,'forward_angle_delta':da,'tilt':t,'target_offset':off,'target_z_shift':dz,'over':ov,'mouth_target':list(target),'mouth_forward':list(f)};rows.append(row);print('POSE',i,'gap',round(gap*1000,2),ov,flush=True)
 if not any(ov.values()):json.dump(row,open('sip_pose_candidate.json','w'),indent=2);print('CLEAN',row,flush=True);break
json.dump(rows,open('sip_pose_scan.json','w'),indent=2)
