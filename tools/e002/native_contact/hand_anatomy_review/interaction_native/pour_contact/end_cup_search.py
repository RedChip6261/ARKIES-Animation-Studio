import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];E=capture(r);K=capture(kr);kb=basis_capture(kr);A=json.load(open('handoff_rigid_candidate.json'));B=json.load(open('sip_pose_candidate.json'));G=json.load(open('palmar_grip_candidates.json'));KG=Matrix(G['krishna_far_cup'][1]['matrix']);S=Matrix(B['cup'])@Quaternion(Vector((0,0,1)),math.radians(B['az']-A['hero_az'])).to_matrix().to_4x4();BD=bvh(*mesh(body));SC=bvh(*mesh(cloth));SH=bvh(*mesh(shirt));V,F=mesh(cup);M0=cup.matrix_world.copy();rank=[]
def mat(x):return [list(a)for a in x]
for x in [-.46,-.40,-.34,-.28,-.22,-.16]:
 for y in [-.47,-.42,-.37,-.32,-.27]:
  for z in [.73,.79,.85,.91]:
   for yaw in [-60,-30,0,30,60,90]:
    M=object_from_pose((x,y,z),Quaternion(Vector((0,0,1)),math.radians(yaw)));T=np.array(M@M0.inverted());CB=bvh(V@T[:3,:3].T+T[:3,3],F)
    if any(CB.overlap(B)for B in [BD,SC,SH]):continue
    H=grip_hand(M,KG,A['hero_az']);a=solve_arm(kr,'Far',H,K,limit=45)
    if a:rank.append((a[3]+a[1]*.001+.3*(M.translation-S.translation).length,M,H,a))
rank.sort(key=lambda x:x[0]);print('END FEASIBLE',len(rank),flush=True);rows=[]
for i,(score,M,H,a) in enumerate(rank[:55]):
 restore(kr,kb);apply_absolute(kr,a[0]);cup.matrix_world=M;bpy.context.view_layer.update();v,f=mesh(hero);HB=bvh(v,f);CB=bvh(*mesh(cup));ov={'actor':len(BD.overlap(HB)),'cup_hero':len(CB.overlap(HB)),'cloth_hero':len(SC.overlap(HB))+len(SH.overlap(HB))};row={'i':i,'score':score,'cup':mat(M),'H':mat(H),'wrist':a[1],'swivel':a[2],'over':ov};rows.append(row);print('END',i,ov,flush=True)
 if not any(ov.values()):json.dump(row,open('handoff_cup_end_candidate.json','w'),indent=2);print('CLEAN',row,flush=True);break
json.dump(rows,open('handoff_end_scan.json','w'),indent=2)
