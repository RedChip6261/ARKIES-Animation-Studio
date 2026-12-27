"""True connected native skirt-to-pallu waist tuck for Ila. Reuse actual
shoulder drape and woven trim; replace only the lower waist interface. Guard
all complete body/wardrobe contacts and whole-wrap self intersections."""
from pathlib import Path
import numpy as np,json,hashlib,sys
from scipy.interpolate import PchipInterpolator
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
role=sys.argv[sys.argv.index('--')+1];R=Path(__file__).resolve().parents[1];src=R/'output'/role;trial=role+'_connected_wrap_v2_trial';o=R/'output'/trial;o.mkdir(exist_ok=True);g=np.load(src/'geometry.npz');P=g['p'];C=g['c'];T=g['tri'];rec=json.load(open(src/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};sk=next(k for k in parts if 'continuous axial quad skirt' in k);belt=next(k for k in parts if 'fitted waist edging' in k);pal=next(k for k in parts if 'single continuous shoulder-to-back' in k)
a,n=parts[sk];S0=P[a:a+n].reshape(102,144,3);SC=C[a:a+n].reshape(S0.shape);sf=[[i-a for i in f]for f in F if min(f)>=a and max(f)<a+n]
pa,pn=parts[pal];D0=P[pa:pa+pn].reshape(258,73,3);DC=C[pa:pa+pn].reshape(D0.shape)
z=S0[:,:,2].mean(1);ui=np.linspace(0,1,102);oldrx=np.max(abs(S0[:,:,0]),axis=1);hem=oldrx[0];waist=oldrx[-1];peak=min(oldrx.max(),max(hem*1.045,waist*1.19));target=PchipInterpolator([0,.20,.40,.60,.72,.85,1],[hem,hem*1.004,hem*.994,peak*.99,peak,peak*.955,waist])(ui)
# Natural gentle hip profile (only excessive horizontal bulge is reduced).
# Rear cloth support and exact top ring remain unchanged.
S=S0.copy();sx=np.minimum(1,target/oldrx);S[:,:,0]*=sx[:,None];S[-1]=S0[-1]
front_ids=np.flatnonzero(S[-1,:,1]<S[-1,:,1].mean()-.05);x=S[-1,front_ids,0];aidx=front_ids[np.argmin(abs(x-D0[0,0,0]))];bidx=front_ids[np.argmin(abs(x-D0[0,-1,0]))]
# increasing x direction along negative front-left skirt arc
arc=list(range(aidx,bidx+1)) if aidx<=bidx else list(range(aidx,144))+list(range(bidx+1))
if len(arc)>45 or len(arc)<5:raise RuntimeError((aidx,bidx,arc))
A=S[-1,arc];arcX=A[:,0];assert np.all(np.diff(arcX)>0),(arcX,arc)
t=np.linspace(0,1,73);Aparam=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))];Aparam/=Aparam[-1];seam=np.column_stack([np.interp(t,Aparam,A[:,j])for j in range(3)])
# No duplicate pallu row0: actual seam uses native skirt ring indices.
nS=102*144;nD=(258-1)*73;ff=list(sf)
for i in range(257-1):
 for j in range(72):a=nS+i*73+j;ff.append([a,a+1,a+74,a+73])
# angular zipper between skirt arc and exact shifted first pallu ring
aids=[101*144+j for j in arc];bids=list(range(nS,nS+73));i=j=0
while i<len(aids)-1 or j<len(bids)-1:
 nxtA=Aparam[i+1] if i+1<len(aids) else 1.e9;nxtB=t[j+1]if j+1<len(bids)else 1.e9
 if nxtA<nxtB:ff.append([aids[i],aids[i+1],bids[j]]);i+=1
 else:ff.append([aids[i],bids[j+1],bids[j]]);j+=1
sets=list(map(set,ff));coll={}
for k,(off,nc) in parts.items():
 if k not in [sk,pal,belt] and ('integrated CC0' in k or 'Wardrobe' in k or 'scroll case' in k or k.startswith('Vishakha •')):
  f=[[v-off for v in q]for q in F if min(q)>=off and max(q)<off+nc];coll[k]=BVHTree.FromPolygons(P[off:off+nc].tolist(),f,all_triangles=False,epsilon=0)
best=None;attempt=[]
# Smoothly transition into unchanged upper drape; preserve actual upper pallu
# and rear cloth beyond the lower waist tuck. Different blend lengths audited.
for blend in [24,34,42,60]:
 for lift in [.0015,.003,.006,.009,.013]:
  D=D0.copy();u=np.linspace(0,1,blend+1)[:,None,None]
  A1=D0[blend];A2=D0[blend+1];tangent=(A2-A1)*blend
  # Hermite rise: exact same seam, smooth direction matching upper cloth.
  v0=(A1-seam)*.76
  D[:blend+1]=(2*u**3-3*u**2+1)*seam[None]+(u**3-2*u**2+u)*v0[None]+(-2*u**3+3*u**2)*A1[None]+(u**3-u**2)*tangent[None]
  D[0]=seam;D[blend]=A1
  # Native skin/blouse support rays along front normal. Min-filter plus
  # smooth conservative support keeps jagged previous local pushes out.
  support=np.full((blend+1,73),1.0)
  for ri in range(1,blend):
   for ci in range(73):
    q=D[ri,ci]
    for mk,bt in coll.items():
     if not ('integrated CC0' in mk or 'fitted choli' in mk):continue
     hit,_,__,dist=bt.ray_cast(Vector((float(q[0]),-.70,float(q[2]))),Vector((0,1,0)),1.10)
     if hit is not None:support[ri,ci]=min(support[ri,ci],float(hit.y)-.0035)
  yy=D[:blend+1,:,1].copy();env=np.minimum(yy,support);env[0]=seam[:,1];env[-1]=A1[:,1]
  smoothed=gaussian_filter1d(gaussian_filter1d(minimum_filter1d(env,size=3,axis=1),1.45,axis=1),1.05,axis=0)
  ww=np.sin(np.pi*np.linspace(0,1,blend+1))**.65
  D[1:blend,:,1]=np.minimum(env[1:blend],smoothed[1:blend]*(ww[1:blend,None])+env[1:blend]*(1-ww[1:blend,None]))-lift*ww[1:blend,None]
  D[0]=seam;D[blend]=A1
  Q=np.concatenate([S.reshape(-1,3),D[1:].reshape(-1,3)]).astype('f');b=BVHTree.FromPolygons(Q.tolist(),ff,all_triangles=False,epsilon=0);ps=[(i,j)for i,j in b.overlap(b)if i<j and not sets[i]&sets[j]];cross={k:len(b.overlap(x))for k,x in coll.items()};s=len(ps);attempt.append({'blend_rows':blend,'front_lift_m':lift,'self':s,'cross':cross});print('trial',blend,lift,'self',s,'cross',cross,flush=True)
  score=s+sum(cross.values())
  if best is None or score<best[0]:best=(score,Q,blend,lift,s,cross)
  if score==0:break
 if best[0]==0:break
score,Q,blend,lift,selfn,cross=best
# Same connected mesh, source indices shared at seam. Keep original decorative
# pallu/hem color, add faint upper woven border tint in skirt itself.
Cs=SC.copy();u=ui[:,None];pals=rec['design']['palette'];base=np.array(list(bytes.fromhex(pals[0])),float)/255;light=np.array(list(bytes.fromhex(pals[2])),float)/255
w=np.clip((u-.96)/.04,0,1);w=w*w*(3-2*w);edge=np.exp(-((u-.982)/.0045)**2);woven=np.broadcast_to(base,(102,144,3)).copy();woven=woven*(1-edge[:,:,None]*.55)+light*edge[:,:,None]*.55;Cs=Cs*(1-w[:,:,None])+woven*w[:,:,None]
col=np.concatenate([Cs.reshape(-1,3),DC[1:].reshape(-1,3)]).astype('f')
tri=np.zeros((sum(len(f)-2 for f in ff),7),'i');tri[:,:3]=[[f[0],f[i],f[i+1]]for f in ff for i in range(1,len(f)-1)];tri[:,3]=1
nP=[];nC=[];nT=[];nF=[];nSE=[];nv=nt=0
for sec in rec['sections']:
 k,a,n,t0,tn,*_=sec
 if k in [pal,belt]:continue
 if k==sk:p=Q;c=col;t=tri.copy();f=ff;k='Wardrobe • connected native woven skirt and continuous pallu'
 else:p=P[a:a+n];c=C[a:a+n];f=[[i-a for i in v]for v in F if min(v)>=a and max(v)<a+n];t=T[t0:t0+tn].copy();t[:,:3]-=a
 nSE.append([k,nv,len(p),nt,len(t),sec[-1]]);nP.append(p);nC.append(c);nF.extend([[i+nv for i in f0]for f0 in f]);t[:,:3]+=nv;nT.append(t);nv+=len(p);nt+=len(t)
p=np.concatenate(nP).astype('f');c=np.concatenate(nC).astype('f');tt=np.concatenate(nT).astype('i');source=rec['geometrySHA'];rec['role']=trial;rec['sections']=nSE;rec['polygons']=nF;rec['counts']={'vertices':len(p),'triangles':len(tt),'nativePolygons':len(nF),'quads':sum(len(f)==4 for f in nF)};rec['geometrySHA']=hashlib.sha256(p.tobytes()+tt.tobytes()).hexdigest();rec['garment']['connected_wrap_skin_bind_ranges']={'skirt_vertices':nS,'pallu_vertices':nD,'shared_seam_skirt_arc':arc};np.savez_compressed(o/'geometry.npz',p=p,tri=tt,c=c);json.dump(rec,open(o/'native.json','w'),indent=1)
# independent union-find connectivity on native polygon edges
parent=list(range(len(Q)))
def root(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
for f in ff:
 a=root(f[0])
 for b in f[1:]:parent[root(b)]=a
islands=len(set(root(i)for i in range(len(Q))))
rep={'role':rec['role'],'source_sha':source,'geometry_sha':rec['geometrySHA'],'actual_connected_cloth_islands':islands,'actual_topology_shared_skirt_ring_vertices':len(arc),'skirt_vertices':nS,'pallu_vertices':nD,'blend_rows':blend,'front_lift_m':lift,'raw_whole_wrap_self_pairs':selfn,'raw_cross':cross,'verdict':'PASS'if score==0 and islands==1 else 'RED','attempts':attempt};json.dump(rep,open(o/'connected_wrap_QA.json','w'),indent=2);print(rep,flush=True)
