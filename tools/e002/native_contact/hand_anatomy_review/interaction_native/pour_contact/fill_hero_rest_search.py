import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];E=capture(r);K=capture(kr);eb=basis_capture(r);kb=basis_capture(kr);grip=json.load(open('refined_vessel_grip.json'))['elder_r_pot']['digit_local'];rank=json.load(open('fill_rotated_rank.json'))
def mat(M):return [list(a)for a in M]
# Krishna is listening, before wrist thread action: move Far wrist away from elevated offering/pouring gesture onto lap.
# This uses original mesh and rest skeleton, not a replacement.
for row in rank[:9]:
 restore(r,eb);A=solve_arm(r,'l',Matrix(row['H_l']),E,swivel=row['l_swivel'],limit=42);B=solve_arm(r,'r',Matrix(row['H_r']),E,swivel=row['r_swivel'],limit=42)
 if not A or not B:continue
 for n,q in grip.items():B[0][n]=Matrix(row['H_r'])@Matrix(q)
 apply_absolute(r,{**A[0],**B[0]});cup.matrix_world=Matrix(row['cup']);pot.matrix_world=Matrix(row['pot']);lip.matrix_world=Matrix(row['pot']);bpy.context.view_layer.update();BQ=bvh(*mesh(proxy));SK=bvh(*mesh(cloth));SH=bvh(*mesh(shirt));BD=bvh(*mesh(body));CB=bvh(*mesh(cup));PB=bvh(*mesh(pot));LB=bvh(*mesh(lip));
 if len(BQ.overlap(SK))+len(BQ.overlap(SH))+len(BD.overlap(CB))+len(BD.overlap(PB))+len(BD.overlap(LB)):continue
 opts=[]
 for x in [-.41,-.36,-.31,-.26]:
  for y in [-.38,-.32,-.26]:
   for z in [.64,.69,.74,.79]:
    for yaw in [-15,0,15,30,45,60]:
     M=K['FarHand'].copy();Q=Quaternion(Vector((0,0,1)),math.radians(yaw))@M.to_quaternion();M=Q.to_matrix().to_4x4();M.translation=Vector((x,y,z));a=solve_arm(kr,'Far',M,K,limit=40)
     if a:opts.append((a[3]+a[1]*.001,M,a))
 opts.sort(key=lambda t:t[0]);print('ELDER POSE',row['i'],'opts',len(opts),flush=True)
 for i,(score,M,a) in enumerate(opts[:35]):
  restore(kr,kb);apply_absolute(kr,a[0]);bpy.context.view_layer.update();v,f=mesh(hero);HB=bvh(v,f);ov={'actor':len(BD.overlap(HB)),'cup_hero':len(CB.overlap(HB)),'pot_hero':len(PB.overlap(HB))+len(LB.overlap(HB)),'hero_cloth':len(SK.overlap(HB))+len(SH.overlap(HB))};print('IDLE',i,round(score,3),ov,flush=True)
  if not any(ov.values()):
   # Far forearm/hand collision against own costume, excluding designed shoulder overlap.
   names={g.index:g.name for g in hero.vertex_groups};ids=[k.index for k in hero.data.vertices if sum(w.weight for w in k.groups if names[w.group].startswith(('FarHand','FarDigit')))>.45];cost=[k.index for k in hero.data.vertices if any(names[w.group]=='01 krishna / costume'and w.weight>.45 for w in k.groups)];ha=bvh(v,f[np.any(np.isin(f,ids),axis=1)]);co=bvh(v,f[np.all(np.isin(f,cost),axis=1)]);p=len(ha.overlap(co));print('SELF_CLOTH',p,flush=True)
   if p:continue
   result={**row,'H_k_rest':mat(M),'hero_swivel':a[2],'hero_wrist':a[1],'hero_over':ov,'hero_hand_costume':p};json.dump(result,open('fill_pose_hero_rest_clean.json','w'),indent=2);print('CLEAN',result,flush=True);sys.exit(0)
