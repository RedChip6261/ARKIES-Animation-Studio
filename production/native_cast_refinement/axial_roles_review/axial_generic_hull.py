"""Coherent 102 x 144 native skirt rings: actual lower-body slice hulls,
waist anchored continuous drape, membrane strain + explicit contact gate."""
import bpy,numpy as np,sys,pathlib,json,collections
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);sel=[int(x)for x in a[1].split(',')]if len(a)>1 else [1,7,13,19,25,31,37,43,49];s=bpy.context.scene
objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render];body=next(o for o in objs if 'connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())or'01 • body and hands'in o.name.lower());lower=next(o for o in objs if 'continuous axial quad skirt'in o.name.lower()or'single lower robe circumference'in o.name.lower())
others=[o for o in objs if o!=lower and any(x in o.name.lower()for x in ['continuous fitted torso','fitted choli/tunic','single continuous shoulder-to-back drape','continuous shoulder and rear fabric','woven continuous sash','fitted cloth belt'])]
arm=next(o for o in s.objects if o.type=='ARMATURE');pelvis=next(b for b in arm.pose.bones if b.name.lower().replace('-','')=='pelvis')
s.frame_set(1);bpy.context.view_layer.update();V0,F,E=geom(lower);P0=(arm.matrix_world@pelvis.matrix).copy();FS=[set(f)for f in F];NC=collections.Counter(abs(int(i)-int(j))for i,j in E if abs(i-j)>3).most_common(1)[0][0];assert len(V0)%NC==0;NR=len(V0)//NC;assert NR>10 and NC>20;(print('actual native ring grid',NR,NC,flush=True))
assert np.mean(np.diff(V0.reshape(NR,NC,3)[:,:,2].mean(1))>0)>.8
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
blend=np.repeat(sm((np.arange(NR)-.75*(NR-1))/(.24*(NR-1))),NC);mob=np.repeat(1-.88*sm((np.arange(NR)-.93*(NR-1))/(.07*(NR-1))),NC)
# Reject hands/arms from body envelope even when they cross waist height.
group={g.index:g.name.lower()for g in body.vertex_groups};mask=[]
for v in body.data.vertices:
 weights={group[g.group]:g.weight for g in v.groups if g.group in group};b=sum(w for n,w in weights.items()if any(x in n for x in ['pelvis','thigh','shin','foot','toe','spine']))
 mask.append(b>.45)
mask=np.array(mask);print('body axial mask',mask.sum(),len(mask),flush=True)
def hull(points):
 pts=sorted(set(map(tuple,points)))
 if len(pts)<3:return np.array(pts)
 def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
 lo=[]
 for p in pts:
  while len(lo)>=2 and cross(lo[-2],lo[-1],p)<=0:lo.pop()
  lo.append(p)
 hi=[]
 for p in reversed(pts):
  while len(hi)>=2 and cross(hi[-2],hi[-1],p)<=0:hi.pop()
  hi.append(p)
 return np.array(lo[:-1]+hi[:-1])
def radial_envelope(Q,B,BE):
 q=Q.copy();R=Q.reshape(NR,NC,3);D=np.zeros((NR,NC));bodypts=B[mask]if len(mask)==len(B) else B
 eb=BE
 if len(mask)==len(B):eb=eb[mask[eb[:,0]]&mask[eb[:,1]]]
 A=B[eb[:,0]];C=B[eb[:,1]]
 for i in range(NR-3):
  row=R[i];lo=row[:,2].min()-.014;hi=row[:,2].max()+.014
  pts=[bodypts[(bodypts[:,2]>=lo)&(bodypts[:,2]<=hi),:2]]
  dz=C[:,2]-A[:,2]
  for zz in [lo,hi]:
   ok=((A[:,2]-zz)*(C[:,2]-zz)<=0)&(abs(dz)>1e-9)
   t=(zz-A[ok,2])/dz[ok];pts.append(A[ok,:2]+(C[ok,:2]-A[ok,:2])*t[:,None])
  p=np.concatenate(pts)
  if len(p)<3:continue
  H=hull(p)
  if len(H)<3:continue
  center=row[:,:2].mean(0);V=row[:,:2]-center;rad=np.linalg.norm(V,axis=1);direction=V/np.maximum(rad[:,None],1e-9)
  # Convex hull outward halfspace: ray entry/exit radii.
  E=np.roll(H,-1,axis=0)-H;N=np.column_stack((E[:,1],-E[:,0]));N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-9)
  bounds=np.sum((H-center)*N,axis=1)+.008
  den=direction@N.T
  far=np.where(den>1e-8,bounds[None,:]/np.where(abs(den)>1e-8,den,1),np.inf).min(1)
  near=np.where(den<-1e-8,bounds[None,:]/np.where(abs(den)>1e-8,den,1),-np.inf).max(1)
  ok=(far>0)&(far>=near)&np.isfinite(far)
  D[i,ok]=np.maximum(0,far[ok]-rad[ok])
 # Smooth only expansion, keeping required envelope; broad local support.
 d=D.copy()
 for _ in range(5):
  sm0=.56*d+.22*np.roll(d,1,1)+.22*np.roll(d,-1,1);sm0[1:-1]=.60*sm0[1:-1]+.20*sm0[:-2]+.20*sm0[2:];d=np.maximum(D,sm0)
 # Keep waist support; directly adjust horizontal vectors only.
 d*=1-.9*sm((np.arange(NR)-.87*(NR-1))/(.13*(NR-1)))[:,None]
 for i in range(NR):
  V=R[i,:,:2]-R[i,:,:2].mean(0);V/=np.maximum(np.linalg.norm(V,axis=1)[:,None],1e-10)
  q.reshape(NR,NC,3)[i,:,:2]+=V*d[i,:,None]
 return q
# membrane regularization of actual edges, no primitive replacement.
ei,ej=E.T;rest=np.linalg.norm(V0[ej]-V0[ei],axis=1);deg=np.maximum(np.bincount(np.r_[ei,ej],minlength=len(V0)),1)
def relax(Q):
 for _ in range(3):
  d=Q[ej]-Q[ei];l=np.linalg.norm(d,axis=1);delta=l-np.clip(l,rest*.83,rest*1.17);delta[rest<.0005]=0
  v=d*(np.clip(delta,-.01,.01)/np.maximum(l,1e-9))[:,None]*.5
  shift=np.column_stack([np.bincount(ei,weights=v[:,k],minlength=len(Q))-np.bincount(ej,weights=v[:,k],minlength=len(Q))for k in range(3)])
  Q+=.75*shift/deg[:,None]*mob[:,None]
 return Q
rows=[]
for f in sel:
 s.frame_set(f);bpy.context.view_layer.update();V,_,_=geom(lower);B,BF,BE=geom(body);bt=tree(B,BF);obs=[('body',bt)]+[(o.name,tree(v,fs))for o in others for v,fs,e in [geom(o)]]
 def cnt(q):
  t=tree(q,F);pairs=[set(t.overlap(x))for n,x in obs];return [len(x)for x in pairs]+[len(selfpairs(t,FS))],pairs
 old,_=cnt(V);M=np.array((arm.matrix_world@pelvis.matrix)@P0.inverted());world=V0@M[:3,:3].T+M[:3,3];Q=world*(1-blend[:,None])+V*blend[:,None];Q=radial_envelope(Q,B,BE);raw,_=cnt(Q);best=(sum(raw),Q.copy(),raw)
 for it in range(40):
  c,p=cnt(Q)
  if sum(c)<best[0]:best=(sum(c),Q.copy(),c)
  if sum(c)==0:break
  Q=relax(Q)
  for (n,t),pairs in zip(obs,p):
   if pairs:
    X=proj(Q,F,E,t,pairs,clear=.004,spread=4);Q+=(X-Q)*mob[:,None]
  if it%5==0 and c[0]:Q=radial_envelope(Q,B,BE)
  ss=selfpairs(tree(Q,F),FS)
  if ss:
   m=np.zeros(len(Q))
   for i,j in ss:m[list(F[i])+list(F[j])]=1
   lap=lapfun(E,len(Q))
   for _ in range(3):m=np.maximum(m,.55*lap(np.repeat(m[:,None],3,1))[:,0])
   Q+=.24*(lap(Q)-Q)*m[:,None]*mob[:,None]
 score,q,after=best
 rec={'frame':f,'before':old,'envelope':raw,'after':after,'against':[n for n,_ in obs]+['self'],'max_raw_shift_mm':float(np.linalg.norm(q-V,axis=1).max()*1000)}
 rows.append(rec);print(rec,flush=True);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),lower=q.astype('f'))
out.write_text(json.dumps({'frames':rows,'scope':'coherent native body hull; no skin masking; lower garment sample only'},indent=2))
