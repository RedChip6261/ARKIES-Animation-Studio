"""Order original two native leg-panel grids and fit their own actual leg surfaces."""
import bpy,numpy as np,sys,pathlib,json,math
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);sel=[int(x)for x in a[1].split(',')];s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
cloth=next(o for o in s.objects if o.get('coherent_role')=='layer_0'and not o.hide_render);src=s.objects[cloth['source_object']]
vg={g.index:g.name.lower()for g in src.vertex_groups};dominant=[vg[max(v.groups,key=lambda g:g.weight).group]for v in src.data.vertices];N=next(i for i,n in enumerate(dominant)if n.startswith('r-'));assert N%96==0;nr=N//96;assert 2*N<len(src.data.vertices)
bodygroups={g.index:g.name.lower()for g in body.vertex_groups};bodymask={h:np.array([sum(w.weight for w in v.groups if bodygroups.get(w.group,'').startswith(h+'-')and any(k in bodygroups.get(w.group,'')for k in ('thigh','shin','foot','toe')))>0.4 for v in body.data.vertices])for h in ('l','r')}
s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(cloth);FS=[set(x)for x in F];lap=lapfun(E,len(V));rows=[]
for f in sel:
 s.frame_set(f);bpy.context.view_layer.update();Q,F,E=geom(cloth);B,BF,BE=geom(body);bt=tree(B,BF)
 own=[tree(B,[x for x in BF if all(bodymask[h][j]for j in x)])for h in ('l','r')]
 def count(W):
  t=tree(W,F);p=[set(t.overlap(bt)),selfpairs(t,FS)];return [len(x)for x in p],p
 old,p=count(Q);best=(sum(old),Q.copy(),old,None)
 for mode in (.2,.55,.85):
  W=Q.copy()
  for leg in range(2):
   o=leg*N;R=Q[o:o+N].reshape(nr,96,3);C=R[:,:,:2].mean(1);D=R[:,:,:2]-C[:,None,:];r=np.linalg.norm(D,axis=2);th=np.arctan2(D[:,:,1],D[:,:,0]);sign=np.sign(np.median(np.angle(np.exp(1j*(np.roll(th,-1,1)-th)))));k=np.arange(96)*sign*2*np.pi/96;ph=np.unwrap(np.angle(np.mean(np.exp(1j*(th-k[None,:])),axis=1)))
   for _ in range(4):ph[1:-1]=.65*ph[1:-1]+.175*(ph[:-2]+ph[2:])
   A=ph[:,None]+k[None,:];z=R[:,:,2].copy();mean=z.mean(1);z=mean[:,None]+(z-mean[:,None])*(1-mode)
   for i in range(nr-1):z[i+1]+=np.maximum(0,z[i]+.00015-z[i+1])
   required=np.zeros_like(r)
   for i in range(nr):
    for j in range(96):
     x,y=math.cos(A[i,j]),math.sin(A[i,j]);center=C[i];hit,no,k0,d=own[leg].ray_cast(Vector((center[0]+.42*x,center[1]+.42*y,z[i,j])),Vector((-x,-y,0)),.84)
     if hit is not None:required[i,j]=max(0,(hit.x-center[0])*x+(hit.y-center[1])*y+.002-r[i,j])
   delta=required.copy()
   for _ in range(3):v=.5*delta+.25*np.roll(delta,1,1)+.25*np.roll(delta,-1,1);v[1:-1]=.62*v[1:-1]+.19*(v[:-2]+v[2:]);delta=np.maximum(required,v)
   r+=delta;T=R.copy();T[:,:,:2]=C[:,None,:]+r[:,:,None]*np.stack((np.cos(A),np.sin(A)),2);T[:,:,2]=z
   # Anchor the actual bifurcating junction, not a newly modelled crotch.
   m=np.clip((nr-1-np.arange(nr))/7,0,1);m=m*m*(3-2*m);W[o:o+N]=(R+(T-R)*m[:,None,None]).reshape(-1,3)
  dir=np.zeros(len(W));dir[:N]=1;dir[N:2*N]=-1
  for it in range(80):
   c,p2=count(W)
   if sum(c)<best[0]:best=(sum(c),W.copy(),c,[mode,it])
   if not sum(c):break
   if p2[0]:W=proj(W,F,E,bt,p2[0],clear=.0025,spread=3)
   if p2[1]:
    mask=np.zeros(len(W));sep=np.zeros(len(W))
    for i,j in p2[1]:
     A=np.array(F[i]);C=np.array(F[j]);mask[A]=1;mask[C]=1
     if A.mean()<N<=C.mean()<2*N or C.mean()<N<=A.mean()<2*N:sep[A]=1;sep[C]=1
    for _ in range(5):mask=np.maximum(mask,.65*lap(np.repeat(mask[:,None],3,axis=1))[:,0]);sep=np.maximum(sep,.75*lap(np.repeat(sep[:,None],3,axis=1))[:,0])
    W[:,0]+=.0018*sep*dir;W+=.27*(lap(W)-W)*mask[:,None]
  if not best[0]:break
 score,W,c,params=best;rec={'frame':f,'before':old,'after':c,'max_shift_mm':float(np.max(np.linalg.norm(W-Q,axis=1))*1000),'params':params};print(rec,flush=True);rows.append(rec);np.savez_compressed(out.parent/f'ordered_f{f:03}.npz',layer_0=W.astype('f'))
out.write_text(json.dumps({'frames':rows,'leg_vertices_each':N,'scope':'actual independent native leg order and self/body contacts, review only'},indent=2))
