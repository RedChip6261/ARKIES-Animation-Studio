import bpy,math,json,sys,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];E=capture(r);K=capture(kr);eb=basis_capture(r);kb=basis_capture(kr);A=json.load(open('fill_pose_hero_rest_clean.json'));G=json.load(open('palmar_grip_candidates.json'));PG=Matrix(G['elder_r_pot'][0]['matrix']);digits=json.load(open('refined_vessel_grip.json'))['elder_r_pot']['digit_local'];C=Matrix(A['cup']);P=Matrix(A['pot']);H=Matrix(A['H_r']);L=solve_arm(r,'l',Matrix(A['H_l']),E,swivel=A['l_swivel'],limit=42);Kh=solve_arm(kr,'Far',Matrix(A['H_k_rest']),K,swivel=A['hero_swivel'],limit=42);apply_absolute(r,L[0]);apply_absolute(kr,Kh[0]);cup.matrix_world=C;bpy.context.view_layer.update();K0=bvh(*mesh(hero));CB=bvh(*mesh(cup));S0=bvh(*mesh(cloth));SH0=bvh(*mesh(shirt));pv,pf=mesh(pot);lv,lf=mesh(lip);P0=pot.matrix_world.copy();L0=lip.matrix_world.copy();rank=[]
def mat(x):return [list(a)for a in x]
def b_at(V,F,M,old):T=np.array(M@old.inverted());return bvh(V@T[:3,:3].T+T[:3,3],F)
# Keep same pot-relative grip. Upright to moderate tilt starting pose must have no cup/cloth/actor penetration.
for x in [-.24,-.20,-.16,-.12,-.08,-.04,.0,.04]:
 for y in [-.45,-.40,-.35,-.30,-.25,-.20]:
  for z in [.80,.85,.90,.95,1.0]:
   for yaw in [150,180,210]:
    for tilt in [0,10,20]:
     q=Quaternion(Vector((0,1,0)),math.radians(tilt))@Quaternion(Vector((0,0,1)),math.radians(yaw));M=object_from_pose((x,y,z),q);PB=b_at(pv,pf,M,P0);LB=b_at(lv,lf,M,L0)
     if any(B.overlap(V)for B in [PB,LB]for V in [K0,CB,S0,SH0]):continue
     Hr=grip_hand(M,PG,A['pot_az']);a=solve_arm(r,'r',Hr,E,limit=42)
     if a:rank.append((a[3]+a[1]*.001+(P.translation-M.translation).length*.2,M,Hr,a,tilt))
rank.sort(key=lambda x:x[0]);print('feasible',len(rank),flush=True);rows=[]
for i,(score,M,Hr,a,tilt) in enumerate(rank[:45]):
 restore(r,eb);D=a[0]
 for n,q in digits.items():D[n]=Hr@Matrix(q)
 apply_absolute(r,{**L[0],**D});pot.matrix_world=M;lip.matrix_world=M;bpy.context.view_layer.update();BD=bvh(*mesh(body));PR=bvh(*mesh(proxy));SC=bvh(*mesh(cloth));SH=bvh(*mesh(shirt));PB=bvh(*mesh(pot));LB=bvh(*mesh(lip));ov={'actor':len(BD.overlap(K0)),'skin_cloth':len(PR.overlap(SC))+len(PR.overlap(SH)),'cup_skin':len(BD.overlap(CB)),'pot_skin':len(BD.overlap(PB))+len(BD.overlap(LB))};row={'i':i,'score':score,'pot':mat(M),'H_r':mat(Hr),'wrist':a[1],'swivel':a[2],'tilt':tilt,'over':ov};rows.append(row);print('START',i,ov,flush=True)
 if not any(ov.values()):json.dump(row,open('pour_start_candidate.json','w'),indent=2);print('CLEAN',row,flush=True);break
json.dump(rows,open('pour_start_scan.json','w'),indent=2)
