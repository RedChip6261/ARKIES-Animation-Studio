"""Actual native closed necklace cord fitted to Vishakha's independent neck,
 armor and canonical antidote vial, via exact BVH radial ray support."""
import numpy as np,json,pathlib,sys,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};pn=next(k for k in parts if 'antidote pendant' in k);a,n=parts[pn];vial=P[a:a+n];top=vial[vial[:,2]>=vial[:,2].max()-.0001].mean(0);neck=np.array(rec['joints']['joint-neck'])
def fs(a,n):return [[k-a for k in f]for f in F if a<=f[0]<a+n and min(f)>=a and max(f)<a+n]
coll={k:BVHTree.FromPolygons(P[a:a+n].tolist(),fs(a,n),all_triangles=False,epsilon=0)for k,(a,n)in parts.items()if 'integrated CC0' in k or 'Wardrobe' in k or k.startswith('Vishakha •')}
N=170;K=10;th=np.arange(N)*2*math.pi/N;distfront=np.minimum(th,2*math.pi-th);z=neck[2]-.036-(neck[2]-.036-top[2])*(np.maximum(0,1-distfront/1.03))**.78
ff=[]
for i in range(N):
 for j in range(K):ff.append([i*K+j,i*K+(j+1)%K,((i+1)%N)*K+(j+1)%K,((i+1)%N)*K+j])
dirs=np.column_stack([np.sin(th),-np.cos(th),np.zeros(N)])
rad=[]
for i in range(N):
 c=np.array([neck[0],neck[1],z[i]]);d=dirs[i];ray=Vector(tuple(c+.3*d));v=Vector(tuple(-d));hits=[]
 for k,t in coll.items():
  if k==pn:continue
  loc,_,__,dist=t.ray_cast(ray,v,.3)
  if loc is not None:hits.append(.3-dist)
 rad.append(max(hits+[.05]))
rad=np.asarray(rad);r=rad.copy()
for _ in range(8):r=(np.roll(r,-1)+2*r+np.roll(r,1))/4
r=np.maximum(rad,r);best=None
for margin in [.0028,.0045,.007,.010,.014]:
 path=np.column_stack([neck[0]+(r+margin)*dirs[:,0],neck[1]+(r+margin)*dirs[:,1],z]);endpoint=top+np.array([0,0,.0012]);delta=endpoint-path[0];wgt=np.maximum(0,1-distfront/.20)**1.4;path+=wgt[:,None]*delta
 tangent=np.roll(path,-1,axis=0)-np.roll(path,1,axis=0);tangent/=np.linalg.norm(tangent,axis=1)[:,None];a0=np.cross(tangent,[0,0,1]);bad=np.linalg.norm(a0,axis=1)<1e-8;a0[bad]=np.cross(tangent[bad],[1,0,0]);a0/=np.linalg.norm(a0,axis=1)[:,None];b0=np.cross(tangent,a0)
 ang=np.arange(K)*2*math.pi/K;q=path[:,None]+.0014*(a0[:,None]*np.cos(ang)[None,:,None]+b0[:,None]*np.sin(ang)[None,:,None]);q=q.reshape(-1,3);tree=BVHTree.FromPolygons(q.tolist(),ff,all_triangles=False,epsilon=0);cross={k:len(tree.overlap(t))for k,t in coll.items()};score=sum(cross.values())*1000+margin
 if best is None or score<best[0]:best=(score,q,cross,margin,endpoint)
_,q,cross,margin,endpoint=best;start=len(P);tri=np.array([[f[0],f[k],f[k+1]]for f in ff for k in range(1,len(f)-1)],dtype='i');tr=np.zeros((len(tri),7),'i');tr[:,:3]=tri+start;tr[:,3]=1;P=np.vstack([P,q]).astype('f');C=np.vstack([C,np.broadcast_to([.23,.27,.19],q.shape)]).astype('f');rec['sections'].append(['Vishakha • antidote cord',start,len(q),len(T),len(tr),'torso']);T=np.vstack([T,tr]);F.extend([[i+start for i in f]for f in ff]);rec['polygons']=F;rec['counts']={'vertices':len(P),'triangles':len(T),'nativePolygons':len(F),'quads':sum(len(f)==4 for f in F)};rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);json.dump(rec,open(o/'native.json','w'),indent=1)
rep={'role':role,'cord_cross_pairs':cross,'measured_vial_top_near_contact_m':float(np.linalg.norm(endpoint-top)),'radial_clearance_m':margin,'geometry_sha':rec['geometrySHA'],'scope':'Actual native continuous necklace cord; rest only, no dynamic approval'};json.dump(rep,open(o/'antidote_cord_QA.json','w'),indent=2);print(rep,flush=True)
