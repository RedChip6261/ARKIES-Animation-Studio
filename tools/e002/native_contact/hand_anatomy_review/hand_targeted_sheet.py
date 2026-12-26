"""Actual comparable native Blender rest/open and gently curved grasp views.
Renders only diagnostic actor, never separate fake hand. No animation/episode.
"""
import sys,math,json,numpy as np,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from hand_anatomy_targeted import anatomy_maps,apply_anatomy
from hand_sheet_base import s,r,body,B,P,X,Y,Z,W,M,Q,I,center,cam,render,camera
proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
# Refine diagnostic illumination, retaining actual skin material.
for o in s.objects:
 if o.type=='LIGHT':o.data.energy*=.25
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.25
# Rotate the *connected armature* out for anatomical comparison, so sari and
# torso do not naturally occlude the hand. No visibility masking of skin.
# Native whole-arm abduction, same pose and camera before/after.
upper=P['l-upper_arm'];rest=upper.bone.matrix_local.to_quaternion();d=(upper.bone.tail_local-upper.bone.head_local).normalized();desired=Vector((.96,-.20,-.11)).normalized();q=d.rotation_difference(desired);upper.rotation_quaternion=rest.inverted()@q@rest
bpy.context.view_layer.update()
# Dynamic palm frame based on actual posed native phalange bases, normal.
W=P['l-hand'].head.copy();M=P['l-finger-3-1'].head.copy();I=P['l-finger-2-1'].head.copy();Q=P['l-finger-5-1'].head.copy();Y=(M-W).normalized();X=I-Q;X-=Y*X.dot(Y);X.normalize();Z=X.cross(Y).normalized();center=W+Y*.024
# Change camera helpers globals so every before/after is exactly aligned.
import hand_sheet_base as base;base.center=center;base.Y=Y;cam.data.ortho_scale=.34
# Reposition soft light rays with new hand pose, not appearance tricks.
for o,off in zip((o for o in s.objects if o.type=='LIGHT'),[Z*1.0+X*.4-Y*.25,-Z*.8-X*.2,Y*.65+X*.5]):o.location=center+off;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
# Make both actual forearm and all fingertips visible. Camera rotation exact.
views=[('palmar',-Z),('dorsal',Z),('profile',X)]
# Reference joint flexion from static native chains; thumb opposition directs
# the first metacarpal inward (toward index-root), then bends its own joints.
# No artificial cup/grip assertion: relaxed open cup shape only for visual QA.
Flex={'2':(14,23,10),'3':(17,28,12),'4':(21,32,14),'5':(25,35,15)}
def flex(sd,amount=1.):
 # Bone local rotation axes derived from native *rest* palm's transverse axis.
 w=B[sd+'-hand'].head_local;m=B[sd+'-finger-3-1'].head_local;i=B[sd+'-finger-2-1'].head_local;p=B[sd+'-finger-5-1'].head_local;y=(m-w).normalized();x=i-p;x-=y*x.dot(y);x.normalize();z=x.cross(y).normalized();palmar=z*(1 if (B[sd+'-finger-1-3'].tail_local-w).dot(z)>0 else -1)
 for f in range(2,6):
  for j in range(1,4):
   b=P[f'{sd}-finger-{f}-{j}'];axis=(b.bone.tail_local-b.bone.head_local).normalized().cross(palmar).normalized();local=b.bone.matrix_local.to_quaternion().inverted()@axis;b.rotation_quaternion=Quaternion(local,math.radians(Flex[str(f)][j-1]*amount))
 # Rotate thumb toward index/middle with moderate abduction, not through palm.
 b=P[sd+'-finger-1-1'];direction=(b.bone.tail_local-b.bone.head_local).normalized();target=(B[sd+'-finger-2-1'].head_local-b.bone.head_local).normalized();q=direction.rotation_difference(target);q=Quaternion().slerp(q,.35*amount);base=b.bone.matrix_local.to_quaternion();b.rotation_quaternion=base.inverted()@q@base
 for j,deg in [(2,10),(3,13)]:
  b=P[f'{sd}-finger-1-{j}'];axis=(b.bone.tail_local-b.bone.head_local).normalized().cross(palmar).normalized();local=b.bone.matrix_local.to_quaternion().inverted()@axis;b.rotation_quaternion=Quaternion(local,math.radians(deg*amount))
 bpy.context.view_layer.update()
def reset_digits():
 for b in P:
  if '-finger-' in b.name:b.rotation_quaternion=Quaternion()
 bpy.context.view_layer.update()
def mesh():
 dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();v=np.array([(ev.matrix_world@p.co)[:]for p in me.vertices]);f=np.array([list(q.vertices)for q in me.loop_triangles]);ev.to_mesh_clear();return v,f
def make(v,f):
 ids,inv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ids].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
co,delta,weights_old,weights_new,regions,stats=anatomy_maps(body,r)
def audit(label):
 v,f=mesh();rows={}
 # All anatomically isolated distal surfaces: include triangle faces wholly
 # within own segment assignment. Exclude only shared-vertex adjacency.
 for sd in 'lr':
  fs=[f[np.all(np.isin(f,regions[sd][k]),axis=1)]for k in range(1,6)];bs=[make(v,q)for q in fs]
  for i in range(5):
   for j in range(i+1,5):
    n=sum(not bool(set(fs[i][a])&set(fs[j][b]))for a,b in bs[i].overlap(bs[j]))
    if n:rows[sd+str(i+1)+'/'+str(j+1)]=n
 print('AUDIT',label,rows,flush=True);return rows

# Actual rest-to-pose local edge distortion and self-contact diagnostics, all
# hand surfaces, not just the original radial finger proxies.
edge=np.array([e.vertices[:]for e in body.data.edges]);names={g.index:g.name for g in body.vertex_groups};handset=[v.index for v in body.data.vertices if sum(g.weight for g in v.groups if names[g.group]=='l-hand' or names[g.group].startswith('l-finger-'))>.70];hand_edges=edge[np.all(np.isin(edge,handset),axis=1)]
def owncheck(label,Vrest):
 V,F=mesh();f=F[np.all(np.isin(F,handset),axis=1)];b=make(V,f);pairs=b.overlap(b);cross=[(a,b)for a,b in pairs if a<b and not bool(set(f[a])&set(f[b]))];E0=np.linalg.norm(Vrest[hand_edges[:,0]]-Vrest[hand_edges[:,1]],axis=1);E1=np.linalg.norm(V[hand_edges[:,0]]-V[hand_edges[:,1]],axis=1);ratio=E1/np.maximum(E0,1e-6);q={'triangle_pairs_nonadjacent':len(cross),'edges':len(ratio),'ratio_5pct':float(np.percentile(ratio,5)),'ratio_95pct':float(np.percentile(ratio,95)),'compressed_lt_0p55':int((ratio<.55).sum()),'stretched_gt_1p8':int((ratio>1.8).sum())};print('WHOLE_HAND',label,q,flush=True);return q
base.s.cycles.samples=20
baseline={'open':audit('baseline_open')};Vrest,_=mesh();baseline['self_open']=owncheck('before_open',Vrest)
flex('l',1.);baseline['cup']=audit('baseline_gentle_cup');baseline['self_cup']=owncheck('before_cup',Vrest);reset_digits()
result=apply_anatomy(body,r,proxy);after={'open':audit('after_open')};Vrest,_=mesh();after['self_open']=owncheck('after_open',Vrest)
flex('l',1.);after['cup']=audit('after_gentle_cup');after['self_cup']=owncheck('after_cup',Vrest);
if after['self_cup']['triangle_pairs_nonadjacent']==0:
 for name,ray in [('oblique',-Z+.55*X-.15*Y),('profile',X+.2*Z),('dorsal',Z+.35*X)]:render('targeted_gentle_'+name,ray)
reset_digits()
if after['self_cup']['triangle_pairs_nonadjacent']==0:
 for name,ray in views:render('targeted_'+name,ray)
result.update({'baseline':baseline,'candidate':after,'note':'Gentle static curved hand, not a physical object grip. Whole-hand surface comparison; no motion.'});Path('hand_targeted_pose_review.json').write_text(json.dumps(result,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'Ammamma_Hand_Anatomy_Targeted.blend'),compress=True)
