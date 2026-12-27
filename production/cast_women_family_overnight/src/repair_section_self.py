"""Local self-overlap repair for a specific garment section with exact body/other
wardrobe cross-contact guards. Retain only measured improvements.
"""
import numpy as np,json,pathlib,sys,hashlib
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];role=args[0];key=args[1]if len(args)>1 else 'fitted choli';R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};name=next(k for k in parts if key in k);start,n=parts[name];orig=P[start:start+n].astype(float);p=orig.copy()
def fs(off,n):return [[k-off for k in q]for q in F if off<=q[0]<off+n and min(q)>=off and max(q)<off+n]
f=fs(start,n);sets=list(map(set,f));adj=[set()for _ in p]
for face in f:
 for a,b in zip(face,face[1:]+face[:1]):adj[a].add(b);adj[b].add(a)
def bvh(p):return BVHTree.FromPolygons(p.tolist(),f,all_triangles=False,epsilon=0)
coll={}
for k,(off,count) in parts.items():
 if k!=name and ('integrated CC0 body' in k or 'Wardrobe' in k or 'scroll case' in k or k.startswith('Vishakha •')):coll[k]=BVHTree.FromPolygons(P[off:off+count].tolist(),fs(off,count),all_triangles=False,epsilon=0)
def audit(p):
 tree=bvh(p);ps=[(i,j)for i,j in tree.overlap(tree)if i<j and not sets[i]&sets[j]];cross={k:len(tree.overlap(t))for k,t in coll.items()};return ps,cross
current,bc=audit(p);before=len(current);best=before;bestp=p.copy();log=[];best_cross=bc
for itr in range(25):
 if not current:break
 core={k for i,j in current for k in f[i]+f[j]};one=set.union(core,*[adj[k]for k in core]);two=set.union(one,*[adj[k]for k in one]);q=p.copy()
 for k in two:
  alpha=.32 if k in core else .13 if k in one else .045
  q[k]=(1-alpha)*p[k]+alpha*np.mean(p[list(adj[k])],axis=0)
 new,cross=audit(q);disp=float(np.max(np.linalg.norm(q-orig,axis=1)));log.append({'iteration':itr,'before':len(current),'after':len(new),'cross':cross,'affected_vertices':len(two),'maximum_change_m':disp});p=q;current=new
 if len(current)<best and disp<.007 and all(cross[k]<=bc[k]for k in bc):best=len(current);bestp=p.copy();best_cross=cross
 if disp>.007:break
P[start:start+n]=bestp.astype('f');np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();json.dump(rec,open(o/'native.json','w'),indent=1)
result={'role':role,'section':name,'initial_self_pairs':before,'final_self_pairs':best,'cross_before':bc,'cross_after':best_cross,'source_topology_unchanged':True,'unchanged_section_vertices':int((np.linalg.norm(bestp-orig,axis=1)<1e-9).sum()),'unchanged_other_vertices':len(P)-n,'maximum_change_m':float(np.max(np.linalg.norm(bestp-orig,axis=1))),'iterations':log,'geometry_sha':rec['geometrySHA']};json.dump(result,open(o/(key.replace(' ','_')+'_self_repair.json'),'w'),indent=2);print(role,result,flush=True)
