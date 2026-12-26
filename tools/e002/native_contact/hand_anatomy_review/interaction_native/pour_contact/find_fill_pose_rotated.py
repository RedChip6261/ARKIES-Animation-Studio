import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];milk=bpy.data.objects['Buttermilk inside cup'];orig=capture(r);basis=basis_capture(r);G=json.load(open('palmar_grip_candidates.json'))
def mat(x):return [list(y)for y in x]
C=[(i,Matrix(x['matrix']))for i,x in enumerate(G['elder_l_cup'])if x['over']==0];P=[(i,Matrix(x['matrix']))for i,x in enumerate(G['elder_r_pot'])if x['over']==0 and i==0];print('grips',[(i,x.translation[:])for i,x in C],[(i,x.translation[:])for i,x in P],flush=True)
# Mouth/spout on native pot. Lower lip tip is approximately local (-.095,0,.176).
sp=Vector((-.092,0,.176))
def pot_matrix(c,d,tilt=54,gap=.075):
 D=Vector((math.cos(d),math.sin(d),0));yaw=Quaternion(Vector((0,0,1)),d-math.pi);axis=Vector((0,0,1)).cross(D);q=Quaternion(axis,math.radians(tilt))@yaw;M=q.to_matrix().to_4x4();end=c.translation+Vector((0,0,.096+gap))-D*.012;M.translation=end-q@sp;return M
V0,F0=mesh(cup);V1,F1=mesh(pot);V2,F2=mesh(lip);SC=bvh(*mesh(cloth));SH=bvh(*mesh(shirt));KH=bvh(*mesh(hero));
def prop_at(V,F,M,original):
 T=np.array(M@original.inverted());return bvh(V@T[:3,:3].T+T[:3,3],F)
def hitprop(B):return len(B.overlap(SC))+len(B.overlap(SH))+len(B.overlap(KH))
def limb_risk(A,sd):
 D=A[0];up=sd+'-upper_arm';fo=sd+'-forearm';ha=sd+'-hand';p=D[up].translation;q=D[fo].translation;w=D[ha].translation;ss=[p.lerp(q,u)for u in [.35,.5,.65,.8,1.]]+[q.lerp(w,u)for u in [.25,.5,.75,1.]]; ds=[SC.find_nearest(v)[3]for v in ss];return sum(max(0,.030-d)**2 for d in ds)*35
rank=[]
for x in [-.18,-.12,-.06,0,.06]:
 for y in [-.52,-.46,-.40,-.34]:
  for z in [.80,.87,.94]:
   c=object_from_pose((x,y,z));cb=prop_at(V0,F0,c,cup.matrix_world);
   if hitprop(cb):continue
   lc=[]
   for ci,M in C:
    for az in range(0,360,30):
     H=grip_hand(c,M,az);a=solve_arm(r,'l',H,orig,limit=38)
     if a:lc.append((a[3]+a[1]*.001+limb_risk(a,'l'),ci,az,H,a))
   if not lc:continue
   rc=[]
   for azp in range(0,360,30):
    for tilt in [45,55,65]:
     p=pot_matrix(c,math.radians(azp),tilt);pb=prop_at(V1,F1,p,pot.matrix_world);lb=prop_at(V2,F2,p,lip.matrix_world);
     if hitprop(pb)+hitprop(lb)+len(cb.overlap(pb))+len(cb.overlap(lb)):continue
     for pi,M in P:
      for azg in range(0,360,30):
       H=grip_hand(p,M,azg);a=solve_arm(r,'r',H,orig,limit=38)
       if a:rc.append((a[3]+a[1]*.001+limb_risk(a,'r'),pi,azp,tilt,p,H,a,azg))
   if not rc:continue
   lc.sort(key=lambda a:a[0]);rc.sort(key=lambda a:a[0]);
   for L in lc[:3]:
    for R in rc[:3]:rank.append((L[0]+R[0],c,L,R))
rank.sort(key=lambda x:x[0]);print('kinematic feasible',len(rank),flush=True)
# Actual evaluated static skin/cloth/objects and actor crossings, first 80 best candidates.
K=bvh(*mesh(hero));rows=[]
rr=json.load(open('refined_vessel_grip.json'))['elder_r_pot']['digit_local']
json.dump([{'i':i,'score':q[0],'cup':mat(q[1]),'pot':mat(q[3][4]),'cup_grip':q[2][1],'cup_az':q[2][2],'pot_grip':q[3][1],'pot_direction':q[3][2],'pot_tilt':q[3][3],'pot_az':q[3][7],'l_wrist':q[2][4][1],'r_wrist':q[3][6][1],'l_swivel':q[2][4][2],'r_swivel':q[3][6][2],'H_l':mat(q[2][3]),'H_r':mat(q[3][5])} for i,q in enumerate(rank[:80])],open('fill_rotated_rank.json','w'),indent=2)
for i,(score,c,L,R) in enumerate(rank[:45]):
 restore(r,basis);D=R[6][0];
 for n,q in rr.items():D[n]=R[5]@Matrix(q)
 apply_absolute(r,{**L[4][0],**D});cup.matrix_world=c;milk.matrix_world=c;pot.matrix_world=R[4];lip.matrix_world=R[4];bpy.context.view_layer.update();B=bvh(*mesh(body));Q=bvh(*mesh(proxy));S=bvh(*mesh(cloth));V=bvh(*mesh(shirt));CB=bvh(*mesh(cup));PB=bvh(*mesh(pot));LB=bvh(*mesh(lip));ov={'actor':len(B.overlap(K)),'skin_cloth':len(Q.overlap(S))+len(Q.overlap(V)),'cup_skin':len(CB.overlap(B)),'pot_skin':len(PB.overlap(B))+len(LB.overlap(B)),'cup_hero':len(CB.overlap(K)),'pot_hero':len(PB.overlap(K))+len(LB.overlap(K)),'vessels':len(CB.overlap(PB))+len(CB.overlap(LB)),'cloth_props':len(CB.overlap(S))+len(PB.overlap(S))+len(LB.overlap(S))+len(CB.overlap(V))+len(PB.overlap(V))+len(LB.overlap(V))}
 row={'i':i,'score':score,'over':ov,'cup':mat(c),'pot':mat(R[4]),'cup_grip':L[1],'cup_az':L[2],'pot_grip':R[1],'pot_direction':R[2],'pot_tilt':R[3],'pot_az':R[7],'l_wrist':L[4][1],'r_wrist':R[6][1],'l_swivel':L[4][2],'r_swivel':R[6][2],'H_l':mat(L[3]),'H_r':mat(R[5])};rows.append(row);print('POSE',i,round(score,3),sum(ov.values()),ov,flush=True)
 if not any(ov.values()):
  json.dump(row,open('fill_pose_rotated_supported.json','w'),indent=2);print('CLEAN',row,flush=True);break
json.dump(rows,open('fill_pose_rotated_scan.json','w'),indent=2)
