"""Fix exact nonadjacent intersections in native simian quad cage, preserve every nonlocal vertex."""
import numpy as np,json,pathlib,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parents[1];w=R/'work';p=np.load(w/'chinni_body.npz')['p'].astype(float);f=json.load(open(w/'chinni_body_faces.json'));orig=p.copy();sets=list(map(set,f));adj=[set()for _ in p]
for face in f:
 for a,b in zip(face,face[1:]+face[:1]):adj[a].add(b);adj[b].add(a)
def pairs(p):
 bv=BVHTree.FromPolygons(p.tolist(),f,all_triangles=False,epsilon=0)
 return [(i,j)for i,j in bv.overlap(bv)if i<j and not sets[i]&sets[j]]
log=[];current=pairs(p);best=len(current);bestp=p.copy()
for itr in range(20):
 if not current:break
 core={k for i,j in current for k in f[i]+f[j]};one=set.union(core,*[adj[k]for k in core]);two=set.union(one,*[adj[k]for k in one]);q=p.copy()
 for k in two:
  alpha=.42 if k in core else .20 if k in one else .08
  q[k]=(1-alpha)*p[k]+alpha*np.mean(p[list(adj[k])],axis=0)
 new=pairs(q);log.append({'iteration':itr,'before':len(current),'after':len(new),'affected_vertices':len(two),'max_displacement_m':float(np.linalg.norm(q-orig,axis=1).max())});p=q;current=new
 if len(current)<best:best=len(current);bestp=p.copy()
print('CHINNI_REPAIR',log,flush=True)
np.savez_compressed(w/'chinni_body_quad_repaired.npz',p=bestp.astype('f'))
json.dump(dict(initial=len(pairs(orig)),final=len(pairs(bestp)),same_indices=True,unchanged_vertices=int(np.sum(np.linalg.norm(bestp-orig,axis=1)<1e-9)),max_displacement_m=float(np.linalg.norm(bestp-orig,axis=1).max()),iterations=log),open(w/'chinni_quad_repair.json','w'),indent=2)
