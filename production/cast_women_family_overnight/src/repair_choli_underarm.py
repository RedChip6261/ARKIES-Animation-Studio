"""Remove offset-shell folds in a tight armpit by moving only intersecting
blouse neighbourhoods toward the actual underlying skin, with exact cross guards."""
import numpy as np,json,pathlib,sys,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};name=next(k for k in parts if 'fitted choli' in k);start,n=parts[name];orig=P[start:start+n].astype(float);p=orig.copy()
def fs(off,n):return [[k-off for k in q]for q in F if off<=q[0]<off+n and min(q)>=off and max(q)<off+n]
f=fs(start,n);sets=list(map(set,f));adj=[set()for _ in p]
for face in f:
 for a,b in zip(face,face[1:]+face[:1]):adj[a].add(b);adj[b].add(a)
coll={}
for k,(off,n2)in parts.items():
 if k!=name and ('integrated CC0 body' in k or 'Wardrobe' in k or 'scroll case' in k):coll[k]=BVHTree.FromPolygons(P[off:off+n2].tolist(),fs(off,n2),all_triangles=False,epsilon=0)
body=next(v for k,v in coll.items()if 'integrated' in k)
def audit(p):
 tree=BVHTree.FromPolygons(p.tolist(),f,all_triangles=False,epsilon=0);ps=[(i,j)for i,j in tree.overlap(tree)if i<j and not sets[i]&sets[j]];return ps,{k:len(tree.overlap(t))for k,t in coll.items()}
current,bc=audit(p);best=len(current);before=best;bestp=p.copy();bestcross=bc;log=[]
for itr in range(21):
 if not current:break
 core={k for i,j in current for k in f[i]+f[j]};one=set.union(core,*[adj[k]for k in core]);two=set.union(one,*[adj[k]for k in one]);candidates=[]
 for phase in [0,1,2]:
  q=p.copy()
  for k in two:
   loc,norm,idx,dist=body.find_nearest(Vector(tuple(p[k])),.045)
   if loc is None:continue
   loc=np.array(loc);delta=p[k]-loc;d=np.linalg.norm(delta)
   # Actual blouse offset was 9mm; keep at least 1.8mm from skin. Candidate
   # only used if exact body collision count remains unchanged.
   shrink=max(0,d-.0018)*(.42 if k in core else .22 if k in one else .08)
   if phase==0:q[k]-=shrink*delta/max(d,1e-9)
   elif phase==1:q[k]-=shrink*.65*delta/max(d,1e-9);q[k]+=(.18 if k in core else .05)*(np.mean(p[list(adj[k])],axis=0)-p[k])
   else:q[k]+=(.28 if k in core else .08)*(np.mean(p[list(adj[k])],axis=0)-p[k])
  ps,cross=audit(q);disp=float(np.max(np.linalg.norm(q-orig,axis=1)))
  if all(cross[k]<=bc[k]for k in bc)and disp<.009:candidates.append((len(ps),disp,q,ps,cross,phase))
 if not candidates:break
 candidates.sort(key=lambda q:(q[0],q[1]));s,disp,p,current,cross,phase=candidates[0];log.append({'iteration':itr,'remaining':s,'cross':cross,'max_change_m':disp,'phase':phase});
 if s<best:best=s;bestp=p.copy();bestcross=cross
 if itr>5 and s>=best and log[-1]['remaining']==log[-5]['remaining']:break
P[start:start+n]=bestp.astype('f');np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();json.dump(rec,open(o/'native.json','w'),indent=1)
result={'role':role,'initial_self_pairs':before,'final_self_pairs':best,'cross_before':bc,'cross_after':bestcross,'unchanged_other_vertices':len(P)-n,'maximum_change_m':float(np.max(np.linalg.norm(bestp-orig,axis=1))),'iterations':log,'geometry_sha':rec['geometrySHA']};json.dump(result,open(o/'choli_underarm_repair.json','w'),indent=2);print(role,result,flush=True)
