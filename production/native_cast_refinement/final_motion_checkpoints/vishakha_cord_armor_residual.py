import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;cord=next(o for o in s.objects if o.get('coherent_role')=='cord');body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());parts=[o for o in s.objects if o.get('coherent_role')and o!=cord];a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);out=pathlib.Path(a[1]);cache=[];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(cord);B,BF,_=geom(body);obs=[tree(B,BF)]+[tree(v,ff)for o in parts for v,ff,e in [geom(o)]];R=V.reshape(170,10,3);C=R.mean(1);U=C.copy();rad=float(np.median(np.linalg.norm(R-C[:,None,:],axis=2)));FS=[set(x)for x in F]
 def make(U):
  W=np.zeros_like(R)
  for i in range(170):
   tan=U[(i+1)%170]-U[(i-1)%170];tan/=max(np.linalg.norm(tan),1e-9);x=R[i,0]-C[i];x-=tan*np.dot(x,tan)
   if np.linalg.norm(x)<1e-7:x=np.cross(tan,np.array([0.,0.,1.]))
   x/=max(np.linalg.norm(x),1e-9);y=np.cross(tan,x);sg=1 if np.dot(R[i,1]-C[i],y)>0 else -1;rr=min(rad,.22*min(np.linalg.norm(U[(i+1)%170]-U[i]),np.linalg.norm(U[(i-1)%170]-U[i])));A=np.arange(10)*sg*2*np.pi/10;W[i]=U[i]+rr*(np.cos(A)[:,None]*x+np.sin(A)[:,None]*y)
  return W.reshape(-1,3)
 def count(W):
  t=tree(W,F);p=[set(t.overlap(x))for x in obs]+[selfpairs(t,FS)];return list(map(len,p)),p
 old,p=count(V);best=(sum(old),V.copy(),old);W=V.copy()
 for it in range(20):
  c,p=count(W)
  if sum(c)<best[0]:best=(sum(c),W.copy(),c)
  if not sum(c):break
  D=np.zeros_like(U);N=np.zeros(170)
  for T,ps in zip(obs,p):
   for i,j in ps:
    for k in F[i]:
     row=k//10;hit,n,_,_=T.find_nearest(Vector(W[k]));n=np.array(n);delta=W[k]-np.array(hit);r=W[k]-B.mean(0);r[2]=0
     if np.dot(n,r)<0:n=-n
     d=max(.0015,.0025-np.dot(delta,n));D[row]+=n*min(d,.008);N[row]+=1
  D/=np.maximum(N[:,None],1)
  for j in range(3):D=.6*D+.2*np.roll(D,1,axis=0)+.2*np.roll(D,-1,axis=0)
  D[:5]=0;D[-5:]=0;U+=D
  if p[-1]:
   mask=np.zeros(170)
   for i,j in p[-1]:
    for k in list(F[i])+list(F[j]):mask[k//10]=1
   for j in range(3):mask=np.maximum(mask,.65*np.maximum(np.roll(mask,1),np.roll(mask,-1)))
   mask[:5]=0;mask[-5:]=0;U+=.3*(.5*np.roll(U,1,0)+.5*np.roll(U,-1,0)-U)*mask[:,None]
  W=make(U)
 _,W,c=best;cache.append(W.astype('f'));rows.append({'frame':f,'before':old,'after':c,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});print(rows[-1],flush=True)
for f,W in enumerate(cache,1):
 name='Basis'if f==1 else f'Native cloth pose {f:03}';cord.data.shape_keys.key_blocks[name].data.foreach_set('co',W.ravel());cord.data.update()
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
out.write_text(json.dumps({'frames':rows,'scope':'actual centerline armor residual correction trial'},indent=2))
