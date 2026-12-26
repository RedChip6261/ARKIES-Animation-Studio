import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];milk=bpy.data.objects['Buttermilk inside cup'];orig=capture(r);korig=capture(kr);basis=basis_capture(r);kbasis=basis_capture(kr);G=json.load(open('palmar_grip_candidates.json'))
# Valid actual palm and opposing finger grip candidates. Prefer Krishna #1,
# measured 0.6mm palm and 2.3mm thumb surface gap, no triangle crossings.
EG=Matrix(G['elder_l_cup'][0]['matrix']);KG=Matrix(G['krishna_far_cup'][1]['matrix'])
def mat(x):return [list(y)for y in x]
V,F=mesh(cup);C0=cup.matrix_world.copy();SC=bvh(*mesh(cloth));SH=bvh(*mesh(shirt));K0=bvh(*mesh(hero));B0=bvh(*mesh(body));rank=[]
def grip_mesh(o,r,sd):
 v,f=mesh(o);e=sd in 'lr';hn=sd+'-hand'if e else sd+'Hand';names={g.index:g.name for g in o.vertex_groups};ids=[a.index for a in o.data.vertices if sum(w.weight for w in a.groups if names[w.group].startswith((hn,sd+'-finger-' if e else sd+'Digit')))>.35];f=f[np.any(np.isin(f,ids),axis=1)];T=np.array(r.pose.bones[hn].matrix.inverted());v=v@T[:3,:3].T+T[:3,3];return v,f
EV,EF=grip_mesh(body,r,'l');KV,KF=grip_mesh(hero,kr,'Far');
def rig_hand(V,F,H):
 T=np.array(H);return bvh(V@T[:3,:3].T+T[:3,3],F)

for x in [-.24,-.20,-.16,-.12,-.08,-.04]:
 for y in [-.48,-.43,-.38,-.33,-.28]:
  for z in [.78,.83,.88,.93,.98]:
   c=object_from_pose((x,y,z));T=np.array(c@C0.inverted());CB=bvh(V@T[:3,:3].T+T[:3,3],F);
   if len(CB.overlap(SC))+len(CB.overlap(SH)):continue
   eg=[];kg=[]
   for ea in range(0,360,30):
    eh=grip_hand(c,EG,ea);L=solve_arm(r,'l',eh,orig,limit=38)
    if L:eg.append((ea,eh,L,rig_hand(EV,EF,eh)))
   for ka in range(0,360,30):
    kh=grip_hand(c,KG,ka);K=solve_arm(kr,'Far',kh,korig,limit=45)
    if K:kg.append((ka,kh,K,rig_hand(KV,KF,kh)))
   for ea,eh,L,EB in eg:
    for ka,kh,K,KB in kg:
     if EB.overlap(KB):continue
     # Distinct hands must approach opposing sides of a single vessel.
     sep=(eh.translation-kh.translation).length
     if sep<.085:continue
     risk=L[3]+K[3]+.001*(L[1]+K[1]);rank.append((risk,c,ea,eh,L,ka,kh,K))
rank.sort(key=lambda a:a[0]);print('kinematic',len(rank),flush=True);rows=[]
json.dump([{'i':i,'score':q[0],'cup':mat(q[1]),'elder_az':q[2],'hero_az':q[5],'H_l':mat(q[3]),'H_k':mat(q[6]),'elder_swivel':q[4][2],'hero_swivel':q[7][2]} for i,q in enumerate(rank[:100])],open('handoff_kinematic_rank.json','w'),indent=2)
for i,(score,c,ea,eh,L,ka,kh,K) in enumerate(rank[:50]):
 restore(r,basis);restore(kr,kbasis);apply_absolute(r,L[0]);apply_absolute(kr,K[0]);cup.matrix_world=c;milk.matrix_world=c;bpy.context.view_layer.update();B=bvh(*mesh(body));Q=bvh(*mesh(proxy));S=bvh(*mesh(cloth));V=bvh(*mesh(shirt));H=bvh(*mesh(hero));CB=bvh(*mesh(cup));ov={'actor':len(B.overlap(H)),'skin_cloth':len(Q.overlap(S))+len(Q.overlap(V)),'cup_skin':len(CB.overlap(B)),'cup_hero':len(CB.overlap(H)),'cloth_cup':len(CB.overlap(S))+len(CB.overlap(V)),'cloth_hero':len(S.overlap(H))+len(V.overlap(H))};row={'i':i,'score':score,'over':ov,'cup':mat(c),'elder_az':ea,'hero_az':ka,'H_l':mat(eh),'H_k':mat(kh),'elder_wrist':L[1],'hero_wrist':K[1],'elder_swivel':L[2],'hero_swivel':K[2]};rows.append(row);print('POSE',i,ov,flush=True)
 if not any(ov.values()):json.dump(row,open('handoff_rigid_candidate.json','w'),indent=2);print('CLEAN',row,flush=True);break
json.dump(rows,open('handoff_rigid_scan.json','w'),indent=2)
