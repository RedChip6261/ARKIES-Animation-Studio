"""Bounded exact source garment/skin cross-contact repair, no body changes.
Select actual intersecting faces and move only local garment neighborhoods.
"""
import numpy as np,json,pathlib,sys,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];role,gkey,ckey=args[:3];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};gname=next(k for k in parts if gkey in k);cname=next(k for k in parts if ckey in k and k!=gname);a,n=parts[gname];orig=P[a:a+n].astype(float);p=orig.copy()
def fs(off,n):return [[k-off for k in f]for f in F if off<=f[0]<off+n and min(f)>=off and max(f)<off+n]
f=fs(a,n);sets=list(map(set,f));adj=[set()for _ in p]
for face in f:
 for i,j in zip(face,face[1:]+face[:1]):adj[i].add(j);adj[j].add(i)
coll={}
for k,(off,n2)in parts.items():
 if k!=gname and ('integrated CC0' in k or 'Wardrobe' in k or 'scroll case' in k or k.startswith('Vishakha •')):coll[k]=BVHTree.FromPolygons(P[off:off+n2].tolist(),fs(off,n2),all_triangles=False,epsilon=0)
ct=coll[cname]
def audit(q):
 t=BVHTree.FromPolygons(q.tolist(),f,all_triangles=False,epsilon=0);ps=t.overlap(ct);selfs=len([(i,j)for i,j in t.overlap(t)if i<j and not sets[i]&sets[j]]);cross={k:len(t.overlap(v))for k,v in coll.items()};return ps,selfs,cross
pairs,self0,cross0=audit(p);best_count=len(pairs);bestp=p.copy();bestself=self0;bestcross=cross0;prev=best_count;logs=[]
for step in range(20):
 if not pairs:break
 core={v for i,j in pairs for v in f[i]};one=set.union(core,*[adj[k]for k in core]);two=set.union(one,*[adj[k]for k in one]);d=np.zeros_like(p)
 for k in core:
  q=Vector(tuple(p[k]));loc,norm,idx,dist=ct.find_nearest(q,.05)
  if loc is None:continue
  nrm=np.array(norm);delta=p[k]-np.array(loc)
  if 'waist' in gname.lower():
   expected=p[k]-p.mean(0);expected[2]=0;expected/=max(np.linalg.norm(expected),1e-9)
   if nrm@expected<0:nrm=-nrm
   if nrm@expected<.4:nrm=expected
  elif 'integrated CC0' not in cname:
   # open garment surfaces may have opposite normal orientation; choose
   # the outward direction from their centroid, never arbitrary inward push.
   b,c=parts[cname];expected=p[k]-P[b:b+c].mean(0);expected[2]*=.25
   if nrm@expected<0:nrm=-nrm
  signed=delta@nrm;d[k]=nrm*min(.006,max(.0015,.0035-signed))
 # Broadly distribute the small corrective bend through connected quads only.
 nshift=d.copy()
 for k in one-core:
  sel=[j for j in adj[k]if j in core]
  if sel:nshift[k]=np.mean(d[sel],axis=0)*.57
 for k in two-one:
  sel=[j for j in adj[k]if j in one]
  if sel:nshift[k]=np.mean(nshift[sel],axis=0)*.26
 # Evaluate conservative and full amplitude, independently preserve only the
 # candidate which reduces target overlap without increasing body or self.
 candidates=[]
 for scale in [.6,1.0]:
  q=p+nshift*scale;ps,ss,cross=audit(q);disp=float(np.max(np.linalg.norm(q-orig,axis=1)));bodykey=next((k for k in cross if 'integrated CC0' in k),None)
  allowed=(ss<=self0+2 and (bodykey is None or bodykey==cname or cross[bodykey]<=cross0[bodykey]) and disp<=.025)
  if allowed:candidates.append((len(ps),ss,sum(cross.values()),disp,q,ps,cross))
 if not candidates:break
 candidates.sort(key=lambda z:z[:4]);num,ss,total,disp,p,pairs,cross=candidates[0];logs.append({'step':step,'target_pairs':num,'self':ss,'cross':cross,'max_change_m':disp});
 if num<best_count or (num==best_count and ss<bestself):best_count=num;bestp=p.copy();bestself=ss;bestcross=cross
 if step>6 and num>=prev and logs[-1]['target_pairs']==logs[-4]['target_pairs']:break
 prev=num
P[a:a+n]=bestp.astype('f');np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();json.dump(rec,open(o/'native.json','w'),indent=1)
result={'role':role,'garment':gname,'collider':cname,'before_target_pairs':cross0[cname],'after_target_pairs':best_count,'self_before':self0,'self_after':bestself,'cross_before':cross0,'cross_after':bestcross,'unchanged_other_vertices':len(P)-n,'maximum_change_m':float(np.max(np.linalg.norm(bestp-orig,axis=1))),'iterations':logs,'geometry_sha':rec['geometrySHA']};safe=gkey.replace(' ','_')+'_'+ckey.replace(' ','_');json.dump(result,open(o/('cross_repair_'+safe+'.json'),'w'),indent=2);print(role,result,flush=True)
