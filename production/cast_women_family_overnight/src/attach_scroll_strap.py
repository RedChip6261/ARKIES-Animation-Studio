"""Native visible hip-case attachment strap with exact belt/case near-contact;
selects a clear physically constrained surface, no floating object assumption."""
import numpy as np,json,pathlib,math,hashlib
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parents[1];o=R/'output/ila';D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']}
def fs(a,n):return [[k-a for k in f]for f in F if a<=f[0]<a+n and min(f)>=a and max(f)<a+n]
cn=next(k for k in parts if k=='Ila • hip scroll case');co,nn=parts[cn];case=P[co:co+nn];center=case.mean(0);zhi=case[:,2].max();bn=next(k for k in parts if 'fitted waist edging' in k);a,n=parts[bn];belt=P[a:a+n];cy=belt.mean(0)
# Outer side hip anchor on the real belt surface adjacent to the vertical case.
rad=center[:2]-cy[:2];rad/=np.linalg.norm(rad);dist=np.linalg.norm(belt[:,:2]-center[:2],axis=1)+abs(belt[:,2]-belt[:,2].max())*.70
ids=np.argsort(dist)[:8];anchor=belt[ids].mean(0);side=np.array([rad[0],rad[1],0]);tangent=np.array([-rad[1],rad[0],0]);
end=np.array([center[0],center[1],zhi]);coll={k:BVHTree.FromPolygons(P[off:off+n].tolist(),fs(off,n),all_triangles=False,epsilon=0) for k,(off,n)in parts.items()if 'Wardrobe' in k or 'integrated CC0' in k or 'scroll case' in k}
t=np.linspace(0,1,46)[:,None];u=np.linspace(-1,1,9)[None,:];ff=[]
for i in range(len(t)-1):
 for j in range(8):ff.append([i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j])
# A real continuous narrow woven strip follows the outer abdomen and case.
# Candidate arc variations are measured against exact rest collision surfaces.
best=None
for shift in [.001,.0025,.004,.007]:
 for sag in [.003,.006,.010,.016]:
  p0=anchor+side*shift;p1=end+side*.002+[0,0,.0015];ctrl=(p0+p1)/2+side*sag+[0,0,.010]
  path=(1-t)**2*p0+2*(1-t)*t*ctrl+t*t*p1;q=path[:,None,:]+u[:,:,None]*tangent[None,None,:]*.0075;q=q.reshape(-1,3);tree=BVHTree.FromPolygons(q.tolist(),ff,all_triangles=False,epsilon=0);cross={k:len(tree.overlap(tree2))for k,tree2 in coll.items()};score=sum(cross.values())*1000+shift+sag
  if best is None or score<best[0]:best=(score,q,cross,p0,p1)
score,q,cross,p0,p1=best
# preserve exact prior geometry; append native continuous quad strap.
offset=len(P);tri=np.array([[f[0],f[k],f[k+1]]for f in ff for k in range(1,len(f)-1)],dtype='i');tr=np.zeros((len(tri),7),'i');tr[:,:3]=tri+offset;tr[:,3]=1
colors=np.broadcast_to(np.array([.40,.30,.19],dtype='f'),q.shape).copy();colors.reshape(len(t),9,3)[:,[0,-1]]=[.66,.58,.37];P=np.vstack([P,q]).astype('f');C=np.vstack([C,colors]).astype('f');rec['sections'].append(['Ila • hip scroll case strap',offset,len(q),len(T),len(tr),'hips']);F.extend([[i+offset for i in f]for f in ff]);T=np.vstack([T,tr]);rec['polygons']=F;rec['counts']={'vertices':len(P),'triangles':len(T),'nativePolygons':len(F),'quads':sum(len(f)==4 for f in F)};rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);json.dump(rec,open(o/'native.json','w'),indent=1)
json.dump({'role':'ila','strap_cross_pairs':cross,'start_belt_clearance_m':float(np.linalg.norm(p0-anchor)),'end_case_clearance_m':float(np.linalg.norm(p1-end)),'geometry_sha':rec['geometrySHA'],'scope':'Physically adjacent visible hip case attachment in rest pose; dynamic strap unapproved.'},open(o/'scroll_strap_QA.json','w'),indent=2);print('Ila strap',cross,flush=True)
