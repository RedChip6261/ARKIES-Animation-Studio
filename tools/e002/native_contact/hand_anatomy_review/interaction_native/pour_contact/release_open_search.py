import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];A=json.load(open('handoff_rigid_candidate.json'));G=json.load(open('palmar_grip_candidates.json'));KG=Matrix(G['krishna_far_cup'][1]['matrix']);E=capture(r);K=capture(kr);eb=basis_capture(r);kb=basis_capture(kr);C=Matrix(A['cup']);H0=Matrix(A['H_l']);names={g.index:g.name for g in body.vertex_groups};ids=[a.index for a in body.data.vertices if sum(w.weight for w in a.groups if names[w.group].startswith(('l-hand','l-finger-')))>.45]
def mat(M):return [list(a)for a in M]
def trans(M,D):N=M.copy();N.translation+=Vector(D);return N
def opened(targets,amount):
 # Preserve actual bone-root positions and lengths; restore only finger relative rotation, relative to palm.
 for j in range(1,6):
  for k in range(1,4):
   n=f'l-finger-{j}-{k}';p=r.data.bones[n].parent.name;old=E[p].inverted()@E[n];rest=r.data.bones[p].matrix_local.inverted()@r.data.bones[n].matrix_local;u=min(1,amount*(1.25 if j==1 else 1.0));rel=old.to_quaternion().slerp(rest.to_quaternion(),u).to_matrix().to_4x4();rel.translation=old.translation;targets[n]=targets[p]@rel
 return targets

def probe(H,M,u):
 restore(r,eb);restore(kr,kb);A0=solve_arm(r,'l',H,E,limit=46);K0=solve_arm(kr,'Far',grip_hand(M,KG,A['hero_az']),K,limit=48)
 if not A0 or not K0:return None
 apply_absolute(r,opened(A0[0],u));apply_absolute(kr,K0[0]);cup.matrix_world=M;bpy.context.view_layer.update();v,f=mesh(body);BD=bvh(v,f);HB=bvh(*mesh(hero));Q=bvh(*mesh(proxy));SC=bvh(*mesh(cloth));SH=bvh(*mesh(shirt));CB=bvh(*mesh(cup));sf=f[np.all(np.isin(f,ids),axis=1)];BV=bvh(v,sf);selfcross=sum(i<j and not set(sf[i])&set(sf[j])for i,j in BV.overlap(BV));return {'actor':len(BD.overlap(HB)),'elder_cup':len(BD.overlap(CB)),'hero_cup':len(HB.overlap(CB)),'cloth':len(Q.overlap(SC))+len(Q.overlap(SH)),'hand_self':selfcross,'cup_cloth':len(CB.overlap(SC))+len(CB.overlap(SH))}
# Initial phase: actual cup lifts gently while Ammamma opens and drops palm. Test short physical step first.
rank=[]
for d in [(0,0,-1),(.5,-.4,-.8),(.5,.4,-.8),(.8,-.2,-.55),(.8,.2,-.55),(.75,-.6,-.25),(.2,-.8,-.55),(-.2,-.7,-.7)]:
 D=Vector(d).normalized()
 for lift in [.0,.02,.04]:
  # At 25% release, 15mm palm retreat and small cup rise; fingers open early.
  H=trans(H0,D*.015);M=trans(C,(0,0,lift*.25));ov=probe(H,M,.45)
  print('STEP',d,lift,ov,flush=True)
  if ov is not None and not any(ov.values()):rank.append((D,lift))
  if len(rank)>=4:break
 if len(rank)>=4:break
for i,(D,lift)in enumerate(rank):
 print('ROUTE',i,list(D),lift,flush=True);ok=True;out=[]
 for u in [.05,.10,.2,.35,.5,.7,.85,1.]:
  H=trans(H0,D*.060*u);M=trans(C,(0,0,lift*u));ov=probe(H,M,min(1,u*1.8));out.append(ov);print('CHECK',u,ov,flush=True)
  if ov is None or any(ov.values()):ok=False;break
 if ok:
  row={'direction':list(D),'cup_lift':lift,'mid1':mat(trans(H0,D*.06)),'cup_after_release':mat(trans(C,(0,0,lift))),'results':out};json.dump(row,open('release_open_candidate.json','w'),indent=2);print('CLEAN',row,flush=True);break
