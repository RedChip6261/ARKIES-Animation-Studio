"""Review-only outward tension smoothing of exact pallu, reducing skin-cling.
No inward movement; before/after exact native overlap counts determine retention.
"""
import numpy as np,json,pathlib,sys,math,hashlib
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2]) for s in rec['sections']};name=next(k for k in parts if 'continuous shoulder-to-back' in k);off,n=parts[name];nc=73;nr=n//nc;assert nr==258;Q=P[off:off+n].astype(float).reshape(nr,nc,3);orig=Q.copy();faces=[[k-off for k in q]for q in F if off<=q[0]<off+n and min(q)>=off and max(q)<off+n];sets=list(map(set,faces))
coll={}
for k,(a,b) in parts.items():
 if any(x in k.lower()for x in ['integrated cc0 body','fitted choli','quad skirt','fitted waist']):
  ff=[[i-a for i in f]for f in F if a<=f[0]<a+b and min(f)>=a and max(f)<a+b];coll[k]=BVHTree.FromPolygons(P[a:a+b].tolist(),ff,all_triangles=False,epsilon=0)
def audit(q):
 tree=BVHTree.FromPolygons(q.reshape(-1,3).tolist(),faces,all_triangles=False,epsilon=0)
 d={k:len(tree.overlap(t))for k,t in coll.items()};d['nonadjacent_self_pairs']=len([(i,j)for i,j in tree.overlap(tree)if i<j and not sets[i]&sets[j]]);return d
before=audit(Q)
# Convex fabric bridge across local concavities. Upper envelope of outward depth
# keeps the fabric outside every measured collision-cleared XZ sample.
def envelope(rowx,depth):
 h=[]
 for i in range(len(rowx)):
  while len(h)>=2 and (depth[h[-1]]-depth[h[-2]])/max(1e-9,rowx[h[-1]]-rowx[h[-2]])<(depth[i]-depth[h[-1]])/max(1e-9,rowx[i]-rowx[h[-1]]):h.pop()
  h.append(i)
 return np.interp(rowx,rowx[h],depth[h])
for a,b,sgn in [(0,100,-1),(162,258,1)]:
 depth=sgn*Q[a:b,:,1];hull=np.stack([envelope(x,d)for x,d in zip(Q[a:b,:,0],depth)]);delta=np.clip(hull-depth,0,.018)
 for _ in range(10):
  p=np.pad(delta,((1,1),(1,1)),mode='edge');delta=(p[1:-1,1:-1]*4+p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/8
 t=np.linspace(0,1,b-a);mask=np.sin(np.pi*t)**.5
 if sgn==1:mask=np.minimum(1,np.linspace(0,4,b-a))
 Q[a:b,:,1]+=sgn*delta*mask[:,None]
after=audit(Q);retained=sum(after.values())<=sum(before.values())
if not retained:Q=orig;after=before
P[off:off+n]=Q.reshape(-1,3).astype('f');np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();json.dump(rec,open(o/'native.json','w'),indent=1)
rep={'role':role,'before':before,'after':after,'retained':retained,'max_outward_change_m':float(np.max(np.linalg.norm(Q-orig,axis=-1))),'geometry_sha':rec['geometrySHA']};json.dump(rep,open(o/'pallu_tension_QA.json','w'),indent=2);print(rep,flush=True)
