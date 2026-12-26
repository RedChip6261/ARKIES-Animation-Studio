import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];A=json.load(open('handoff_rigid_candidate.json'));G=json.load(open('palmar_grip_candidates.json'));KG=Matrix(G['krishna_far_cup'][1]['matrix']);E=capture(r);K=capture(kr);eb=basis_capture(r);kb=basis_capture(kr);C=Matrix(A['cup']);H0=Matrix(A['H_l']);names={g.index:g.name for g in body.vertex_groups};ids=[a.index for a in body.data.vertices if sum(w.weight for w in a.groups if names[w.group].startswith(('l-hand','l-finger-')))>.45];rid=[a.index for a in body.data.vertices if sum(w.weight for w in a.groups if names[w.group].startswith(('r-hand','r-finger-')))>.45];bands=[o for o in s.objects if 'aged brass bangle'in o.name];bb=json.load(open('handoff_bands_fit.json'))
for sd,q in bb.items():
 p=q['shift'];R=Quaternion((0,1,0),p[3]).to_matrix()
 for o in [o for o in bands if o.name.startswith(sd+' aged brass bangle')]:o.location+=Vector(p[:3]);o.rotation_euler=(R@o.rotation_euler.to_matrix()).to_euler()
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
 apply_absolute(r,opened(A0[0],u));apply_absolute(kr,K0[0]);cup.matrix_world=M;bpy.context.view_layer.update();v,f=mesh(body);BD=bvh(v,f);HB=bvh(*mesh(hero));Q=bvh(*mesh(proxy));SC=bvh(*mesh(cloth));SH=bvh(*mesh(shirt));CB=bvh(*mesh(cup));sf=f[np.all(np.isin(f,ids),axis=1)];BV=bvh(v,sf);selfcross=sum(i<j and not set(sf[i])&set(sf[j])for i,j in BV.overlap(BV));return {'actor':len(BD.overlap(HB)),'elder_cup':len(BD.overlap(CB)),'hero_cup':len(HB.overlap(CB)),'cloth':len(Q.overlap(SC))+len(Q.overlap(SH)),'hand_self':selfcross,'cup_cloth':len(CB.overlap(SC))+len(CB.overlap(SH)),'interhands':len(BV.overlap(bvh(v,f[np.all(np.isin(f,rid),axis=1)]))),'band_skin':sum(len(bvh(*mesh(o)).overlap(BD))for o in bands)}
# Early drop and finger opening clear the cup; then the palm moves outward
# away from Ammamma's own other hand and all four rigid bands.
def delta(x,y,z,u):return Vector((x*u*u,y*u*u,-z*u))
rank=[]
for x in [.06,.08,.10,.04]:
 for y in [-.04,-.06,-.02,-.08]:
  for z in [.035,.045,.025,.055]:
   ok=True
   for u in [.55,1.]:
    H=trans(H0,delta(x,y,z,u));ov=probe(H,C,min(1,u*1.8));print('LATERAL',x,y,z,u,ov,flush=True)
    if ov is None or any(ov.values()):ok=False;break
   if ok:rank.append((x,y,z))
   if len(rank)>=3:break
  if len(rank)>=3:break
 if len(rank)>=3:break
for i,(x,y,z)in enumerate(rank):
 out=[];ok=True
 for u in [.03,.06,.1,.2,.35,.5,.65,.8,.9,1.]:
  ov=probe(trans(H0,delta(x,y,z,u)),C,min(1,u*1.8));out.append(ov);print('CHECK',i,u,ov,flush=True)
  if ov is None or any(ov.values()):ok=False;break
 if ok:
  row={'curve_xyz':[x,y,z],'mid1':mat(trans(H0,delta(x,y,z,1.))),'cup_after_release':mat(C),'results':out};json.dump(row,open('release_curve_candidate.json','w'),indent=2);print('CLEAN',row,flush=True);break
