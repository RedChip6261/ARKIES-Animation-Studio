"""Fit actual woven waist sash as supported single-turn ring; preserve real weave."""
import bpy,numpy as np,sys,pathlib,json,collections
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
lower=next(o for o in s.objects if o.type=='MESH' and ('single lower robe circumference'in o.name.lower()or'continuous axial quad skirt'in o.name.lower()))
o=next(o for o in s.objects if o.type=='MESH'and' woven continuous sash' in ' '+o.name.lower())
groups={g.index:g.name.lower() for g in body.vertex_groups}
torso=np.array([sum(vg.weight for vg in v.groups if any(k in groups.get(vg.group,'') for k in ('pelvis','spine','thigh','chest')))>0.55 for v in body.data.vertices])
rows=[]
for f in (range(1,50) if len(a)<2 else [int(x) for x in a[1].split(",")]):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);_,SF,_=geom(lower);S=np.load(out.parent/f'hull_qa_f{f:03}.npz')['lower'];V,F,E=geom(o);bt,st=tree(B,BF),tree(S,SF);support=tree(B,[face for face in BF if all(torso[j] for j in face)]);FS=[set(x)for x in F]
 def count(Q):
  t=tree(Q,F);p=[set(t.overlap(bt)),set(t.overlap(st)),selfpairs(t,FS)];return [len(x)for x in p],p
 old,_=count(V)
 R=V.reshape(16,128,3);C=R[:,:,:2].mean(1);D=R[:,:,:2]-C[:,None,:];theta=np.arctan2(D[:,:,1],D[:,:,0]);sgn=np.sign(np.median(np.angle(np.exp(1j*(np.roll(theta,-1,1)-theta)))))
 k=np.arange(128)*sgn*2*np.pi/128;ph=np.unwrap(np.angle(np.mean(np.exp(1j*(theta-k[None,:])),axis=1)));ph=np.mean(ph);A=ph+k
 r=np.linalg.norm(D,axis=2);v0=R.copy();z=R[:,:,2].copy();mean=z.mean(1)
 if mean[-1]<mean[0]:direction=-1
 else:direction=1
 for i in range(15):
  z[i+1]+=direction*np.maximum(0,direction*(z[i]-z[i+1])+.0002)
 # Preserve original row height, use actual skin and skirt surface as support.
 Q=R.copy();Q[:,:,2]=z;Q[:,:,:2]=C[:,None,:]+r[:,:,None]*np.stack((np.cos(A),np.sin(A)),axis=1)[None,:,:]
 required=np.zeros((16,128))
 for i in range(16):
  for j in range(128):
   x,y=np.cos(A[j]),np.sin(A[j]);p0=C[i];zz=Q[i,j,2];rbase=r[i,j];hits=[]
   for T in (support,st):
    hit,no,idx,d=T.ray_cast(Vector((p0[0]+.65*x,p0[1]+.65*y,zz)),Vector((-x,-y,0)),1.3)
    if hit is not None:hits.append((hit.x-p0[0])*x+(hit.y-p0[1])*y)
   if hits:required[i,j]=min(.075,max(0,max(hits)+.0045-rbase))
 delta=required.copy()
 for _ in range(6):
  smooth=.55*delta+.225*np.roll(delta,1,axis=1)+.225*np.roll(delta,-1,axis=1)
  smooth[1:-1]=.65*smooth[1:-1]+.175*smooth[:-2]+.175*smooth[2:];delta=np.maximum(required,smooth)
 Q[:,:,:2]+=delta[:,:,None]*np.stack((np.cos(A),np.sin(A)),axis=1)[None,:,:]
 Q=Q.reshape(-1,3);best=(1e8,Q.copy(),None)
 for it in range(30):
  c,p=count(Q)
  if sum(c)<best[0]:best=(sum(c),Q.copy(),c)
  if not sum(c):break
  # Uniformly supported ring; move radially out from precise collision region.
  m=np.zeros(len(Q));lap=lapfun(E,len(Q))
  for pp in p:
   for j,k0 in pp:m[list(F[j])]=1
  for _ in range(3):m=np.maximum(m,.8*lap(np.repeat(m[:,None],3,axis=1))[:,0])
  rr=np.tile(np.stack((np.cos(A),np.sin(A),np.zeros_like(A)),axis=1),(16,1))
  Q+=rr*m[:,None]*.0013
 _,Q,c=best
 rec={'frame':f,'before':old,'after':c,'max_shift_mm':float(np.linalg.norm(Q-V,axis=1).max()*1000)};print(rec,flush=True);rows.append(rec)
 np.savez_compressed(out.parent/f'sash_f{f:03}.npz',sash=Q.astype('f'))
out.write_text(json.dumps({'frames':rows,'scope':'actual woven sash against lower/body/self; not other garment layers'},indent=2))
