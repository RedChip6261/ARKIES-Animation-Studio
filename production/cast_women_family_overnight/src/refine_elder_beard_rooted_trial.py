"""Actual rooted elder beard trial, remove opaque white collar and replace with
individual tapered fibres sampled from native cheek/jaw triangles. Preserve
skin geometry, ears, clothing, rig proportions. No user artistic approval."""
from pathlib import Path
import json,numpy as np,hashlib,sys,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
R=Path(__file__).resolve().parents[1];src=R/'output/elder_pinna_v2_trial';base='elder_beard_rooted_trial';o=R/'output'/base;o.mkdir(exist_ok=True)
g=np.load(src/'geometry.npz');P=g['p'];C=g['c'].copy();T=g['tri'];rec=json.load(open(src/'native.json'));F=rec['polygons'];a,n=rec['sections'][0][1:3];body=P[a:a+n];skin=np.array(list(bytes.fromhex(rec['design']['skin'])),float)/255;z0=rec['neck_plane'];h=rec['design']['height']-z0;cy=-.043
def zone(q):
 z=(q[:,2]-z0)/h;angle=np.arctan2(q[:,0],cy-q[:,1]);top=.202+.115*np.clip((np.abs(angle)-.26)/1.09,0,1)
 return (z>.035)&(z<top)&(abs(angle)<1.47)&(q[:,1]<cy-.010)
# Restore a warm grey skin foundation instead of opaque pale painted patch.
mask=zone(body);c=C[a:a+n];c[mask]=c[mask]*.36+skin*.64
bf=[[i-a for i in f]for f in F if min(f)>=a and max(f)<a+n];tri=np.array([[f[0],f[i],f[i+1]]for f in bf for i in range(1,len(f)-1)]);center=body[tri].mean(1);ids=np.flatnonzero(zone(center));area=np.linalg.norm(np.cross(body[tri[ids,1]]-body[tri[ids,0]],body[tri[ids,2]]-body[tri[ids,0]]),axis=1);area/=area.sum();rng=np.random.default_rng(9304);tree=BVHTree.FromPolygons(body.tolist(),tri.tolist(),all_triangles=True,epsilon=0);N=6;M=10;theta=np.arange(N)*2*np.pi/N;verts=[];cols=[];faces=[];roots=[];visible=0;maxext=0.
for fi in rng.choice(ids,1900,p=area):
 q=body[tri[fi]];s,t=rng.random(2)
 if s+t>1:s=1-s;t=1-t
 root=q[0]*(1-s-t)+q[1]*s+q[2]*t;angle=math.atan2(root[0],cy-root[1]);rootvec=np.array([math.sin(angle),-math.cos(angle),-.13]);rootvec/=np.linalg.norm(rootvec);normal=np.cross(q[1]-q[0],q[2]-q[0]);normal/=max(np.linalg.norm(normal),1e-8)
 if normal@rootvec<0:normal=-normal
 # Short cheek fibres, longer uneven chin growth. Real source skin anchors.
 L=(.0028+.0075*(1-abs(angle)/1.48)**1.3)*rng.uniform(.70,1.35)
 tangent=np.array([-.06*math.sin(angle),.02,-1.]);tangent-=normal*(tangent@normal);tangent/=max(np.linalg.norm(tangent),1e-8)
 u=np.linspace(0,1,M);path=root[None,:]+tangent[None,:]*(u*L)[:,None]+normal[None,:]*(.00012+.00145*np.sin(np.pi*u*.72))[:,None]
 for j in range(1,M):
  near,nn,idx,dist=tree.find_nearest(Vector(path[j]))
  if near is not None and dist<.005 and j<M-2:
   nn=np.array(nn);nn*=1 if nn@normal>0 else -1
   path[j]=np.array(near)+nn*(.00016+.0016*np.sin(np.pi*u[j]*.72))
 axis=np.gradient(path,axis=0);axis/=np.linalg.norm(axis,axis=1,keepdims=True).clip(1e-9);b=np.cross(axis,normal);b/=np.linalg.norm(b,axis=1,keepdims=True).clip(1e-9);d=np.cross(b,axis);rad=rng.uniform(.00019,.00042)*(1-u)**.65+.000045
 surf=path[:,None,:]+rad[:,None,None]*(b[:,None,:]*np.cos(theta)[None,:,None]+d[:,None,:]*np.sin(theta)[None,:,None]);off=len(verts);verts.extend(surf.reshape(-1,3));roots.append(root)
 tone=rng.uniform(.38,.91);basecolor=np.array([.53,.49,.44])*(1-tone)+np.array([.91,.88,.82])*tone;val=basecolor[None,None,:]*(.72+.27*u[:,None,None]);cols.extend(np.broadcast_to(val,surf.shape).reshape(-1,3))
 for i in range(M-1):
  for j in range(N):k=(j+1)%N;faces.append([off+i*N+j,off+i*N+k,off+(i+1)*N+k,off+(i+1)*N+j])
 maxext=max(maxext,float(np.max(np.linalg.norm(path-root,axis=1))))
p=np.asarray(verts,'f');c=np.asarray(cols,'f');tt=np.zeros((sum(len(x)-2 for x in faces),7),'i');tt[:,:3]=[[x[0],x[i],x[i+1]]for x in faces for i in range(1,len(x)-1)];tt[:,3]=4
nP=[];nC=[];nT=[];nF=[];nS=[];nv=nt=0
for sec in rec['sections']:
 k,a,n,t0,tn,*_=sec
 if k.startswith('Face • shaped elder beard'):q,col,t,f=p,c,tt.copy(),faces
 else:q=P[a:a+n];col=C[a:a+n];f=[[i-a for i in x]for x in F if min(x)>=a and max(x)<a+n];t=T[t0:t0+tn].copy();t[:,:3]-=a
 nS.append([k,nv,len(q),nt,len(t),sec[-1]]);nP.append(q);nC.append(col);nF.extend([[i+nv for i in x]for x in f]);t[:,:3]+=nv;nT.append(t);nv+=len(q);nt+=len(t)
Q=np.concatenate(nP).astype('f');CC=np.concatenate(nC).astype('f');TT=np.concatenate(nT).astype('i');old=rec['geometrySHA'];rec['role']=base;rec['sections']=nS;rec['polygons']=nF;rec['counts']={'vertices':len(Q),'triangles':len(TT),'nativePolygons':len(nF),'quads':sum(len(f)==4 for f in nF)};rec['geometrySHA']=hashlib.sha256(Q.tobytes()+TT.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=Q,tri=TT,c=CC);json.dump(rec,open(o/'native.json','w'),indent=1)
report={'role':base,'previous_geometry_sha':old,'geometry_sha':rec['geometrySHA'],'rooted_actual_skin_strands':len(roots),'native_hair_quads':len(faces),'max_root_to_tip_m':maxext,'body_vertex_positions_unchanged':True,'body_skin_color_vertices_refined':int(mask.sum()),'removed_opaque_beard_sheet':True};json.dump(report,open(o/'beard_rooted_QA.json','w'),indent=2);print(report,flush=True)
