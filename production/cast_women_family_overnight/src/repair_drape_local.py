"""Bounded local native contact correction. Only actual recorded intersecting
pallu neighbourhoods move, not unconstrained rays or actor/approved meshes.
"""
import numpy as np,json,pathlib,sys,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];root=pathlib.Path(__file__).resolve().parents[1];out=root/'output'/role
D=np.load(out/'geometry.npz');P=D['p'].copy();original=P.copy();T=D['tri'];C=D['c'];rec=json.load(open(out/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2]) for s in rec['sections']};name=next(k for k in parts if 'continuous shoulder-to-back' in k);ofs,count=parts[name];nc=73;nr=count//nc;assert nr*nc==count and nr==258,(nr,count)
Q=P[ofs:ofs+count].astype(float).reshape(nr,nc,3);orig=Q.copy()
def surf(start,count,pts):
 ff=[list(np.array(i)-start)for i in F if start<=i[0]<start+count and min(i)>=start and max(i)<start+count]
 return BVHTree.FromPolygons(pts.tolist(),ff,all_triangles=False,epsilon=0),ff
coll={}
for k,(o,n) in parts.items():
 if any(x in k.lower()for x in ['integrated cc0 body','fitted choli','quad skirt','fitted waist']):coll[k]=surf(o,n,P[o:o+n])[0]
faces=[list(np.array(i)-ofs) for i in F if ofs<=i[0]<ofs+count and min(i)>=ofs and max(i)<ofs+count];fsets=list(map(set,faces));angles=np.r_[np.zeros(100),np.linspace(0,math.pi,64)[1:-1],np.full(96,math.pi)];N=np.column_stack([np.zeros(nr),-np.cos(angles),np.sin(angles)])
def audit(q):
 tree=BVHTree.FromPolygons(q.reshape(-1,3).tolist(),faces,all_triangles=False,epsilon=0);c={k:tree.overlap(b)for k,b in coll.items()};ps=[(i,j)for i,j in tree.overlap(tree)if i<j and not fsets[i]&fsets[j]]
 r={k:len(v)for k,v in c.items()};r['nonadjacent_self_pairs']=len(ps);return c,r
score=lambda r:sum(v*(8 if 'integrated' in k or 'self' in k else 1)for k,v in r.items())
c,r=audit(Q);best=score(r);bestq=Q.copy();log=[{'step':'before','score':best,**r}]
for step in range(14):
 if not best:break
 d=np.zeros((nr,nc));qflat=Q.reshape(-1,3)
 for k,pairs in c.items():
  if not pairs:continue
  bv=coll[k];verts=set(v for i,j in pairs for v in faces[i])
  for v in verts:
   row,col=divmod(v,nc);direction=N[row];q=Vector(tuple(qflat[v]));loc,norm,idx,dist=bv.find_nearest(q,.055)
   if loc is None:continue
   n=np.array(norm);dot=float(n@direction)
   if dot<0:n=-n;dot=-dot
   signed=(qflat[v]-np.array(loc))@n
   delta=(.0045-signed)/max(dot,.40)
   # Tangential/edge intersection: small local lift even if points already outside.
   delta=max(.002,delta);d[row,col]=max(d[row,col],min(.009,delta))
 # Propagate a bounded local envelope 4-connected across adjacent native quads.
 m=d.copy()
 for _ in range(3):
  p=np.pad(m,((1,1),(1,1)),mode='constant');m=np.maximum(m,.60*np.maximum.reduce([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]))
 p=np.pad(m,((1,1),(1,1)),mode='edge');m=np.maximum(d,(p[1:-1,1:-1]*4+p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/8)
 Q=Q+m[:,:,None]*N[:,None]
 c,r=audit(Q);s=score(r);log.append({'step':step+1,'score':s,'delta_max_m':float(m.max()),**r});print(role,step+1,s,r,flush=True)
 if s<best:best=s;bestq=Q.copy()
 if step>=4 and np.max(np.linalg.norm(Q-orig,axis=-1))>.034:break
Q=bestq;_,final=audit(Q);P[ofs:ofs+count]=Q.reshape(-1,3).astype('f');assert np.array_equal(P[:ofs],original[:ofs])and np.array_equal(P[ofs+count:],original[ofs+count:]);np.savez_compressed(out/'geometry.npz',p=P,tri=T,c=C);rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();rec['garment']['local_contact_scope']='bounded actual pallu static cross-contact repair; dynamic collision not verified';json.dump(rec,open(out/'native.json','w'),indent=1)
json.dump({'role':role,'before':log[0],'best':final,'score':best,'history':log,'unchanged_nonpallu_vertices':len(P)-count,'changed_pallu_vertices':int((np.linalg.norm(Q-orig,axis=-1)>1e-7).sum()),'maximum_change_m':float(np.max(np.linalg.norm(Q-orig,axis=-1))),'geometry_sha':rec['geometrySHA']},open(out/'pallu_local_BVH_QA.json','w'),indent=2)
