"""Measure and locally repair actual native connected body self-intersections.
Source polygon topology and all unaffected vertices remain exactly unchanged.
"""
import numpy as np,json,pathlib,sys,hashlib
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];name,start,n,*_=next(s for s in rec['sections'] if 'integrated CC0 body' in s[0]);f=[[k-start for k in q]for q in F if start<=q[0]<start+n and min(q)>=start and max(q)<start+n];orig=P[start:start+n].astype(float);p=orig.copy();sets=list(map(set,f));adj=[set()for _ in p]
for face in f:
 for a,b in zip(face,face[1:]+face[:1]):adj[a].add(b);adj[b].add(a)
def bvh(p):return BVHTree.FromPolygons(p.tolist(),f,all_triangles=False,epsilon=0)
def pairs(p):
 tree=bvh(p);return [(i,j)for i,j in tree.overlap(tree)if i<j and not sets[i]&sets[j]]
def pallu_count(p):
 s=next((s for s in rec['sections']if 'continuous shoulder-to-back' in s[0]),None)
 if not s:return None
 _,off,n,*_=s;ff=[[k-off for k in q]for q in F if off<=q[0]<off+n and min(q)>=off and max(q)<off+n];tree=BVHTree.FromPolygons(P[off:off+n].tolist(),ff,all_triangles=False,epsilon=0);return len(tree.overlap(bvh(p)))
current=pairs(p);before=len(current);best=before;bestp=p.copy();log=[];bc=pallu_count(p)
for itr in range(24):
 if not current:break
 core={k for i,j in current for k in f[i]+f[j]};one=set.union(core,*[adj[k]for k in core]);two=set.union(one,*[adj[k]for k in one]);q=p.copy()
 for k in two:
  alpha=.36 if k in core else .17 if k in one else .06
  q[k]=(1-alpha)*p[k]+alpha*np.mean(p[list(adj[k])],axis=0)
 new=pairs(q);disp=float(np.max(np.linalg.norm(q-orig,axis=1)));log.append({'iteration':itr,'before':len(current),'after':len(new),'affected_vertices':len(two),'maximum_change_m':disp});p=q;current=new
 if len(current)<best and disp<.0055:best=len(current);bestp=p.copy()
 if disp>.0055:break
P[start:start+n]=bestp.astype('f');np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();json.dump(rec,open(o/'native.json','w'),indent=1)
result={'role':role,'initial_self_pairs':before,'final_self_pairs':len(pairs(bestp)),'pallu_vs_body_before':bc,'pallu_vs_body_after':pallu_count(bestp),'source_topology_unchanged':True,'unchanged_body_vertices':int((np.linalg.norm(bestp-orig,axis=1)<1e-9).sum()),'unchanged_nonbody_vertices':len(P)-n,'maximum_change_m':float(np.max(np.linalg.norm(bestp-orig,axis=1))),'iterations':log,'geometry_sha':rec['geometrySHA']};json.dump(result,open(o/'body_self_contact_QA.json','w'),indent=2);print(role,result,flush=True)
