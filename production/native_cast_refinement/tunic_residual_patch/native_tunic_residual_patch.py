"""Patch only actual failing native baked poses; retain all clear cached frames."""
import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and ('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
pants,tunic,hem=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('layer_0','layer_1','hem')]
def patch(Q,F,E,obstacles,loop=65):
 Q=Q.copy();FS=[set(x)for x in F];lap=lapfun(E,len(Q))
 def count(X):
  t=tree(X,F);p=[set(t.overlap(T))for T in obstacles]+[selfpairs(t,FS)];return [len(k)for k in p],p
 c,p=count(Q);best=(sum(c),Q.copy(),c)
 for i in range(loop):
  if not sum(c):break
  for T,pp in zip(obstacles,p[:-1]):
   if not pp:continue
   Q=proj(Q,F,E,T,pp,clear=.0035 if i<30 else .005,spread=3 if i<40 else 5)
  if p[-1]:
   m=np.zeros(len(Q))
   for j,k in p[-1]:m[list(F[j])+list(F[k])]=1
   for _ in range(3):m=np.maximum(m,.62*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   Q+=.18*(lap(Q)-Q)*m[:,None]
  c,p=count(Q)
  if sum(c)<best[0]:best=(sum(c),Q.copy(),c)
  if i%12==11:Q=best[1].copy();c,p=count(Q)
 return best[1],best[2]
# Exact triangle transport, for tiny correction to tunic movement only.
def carry(V,Q,F,H):
 tri=np.array([(f[0],f[i],f[i+1])for f in F for i in range(1,len(f)-1)],np.int32)
 t=BVHTree.FromPolygons(V.tolist(),tri.tolist(),all_triangles=True);W=H.copy()
 for i,v in enumerate(H):
  hit,n,j,d=t.find_nearest(Vector(v));ids=tri[j];A,B,C=V[ids];u=B-A;w=C-A;h0=np.array(hit)-A
  G=np.array([[u@u,u@w],[u@w,w@w]])
  try:b,c=np.linalg.solve(G,[u@h0,w@h0])
  except np.linalg.LinAlgError:b,c=0.,0.
  W[i]+=np.array([1-b-c,b,c])@(Q[ids]-V[ids])
 return W
def count(P,T,H,PF,TF,HF,bt):
 p,t,h=tree(P,PF),tree(T,TF),tree(H,HF)
 return [len(p.overlap(bt)),len(t.overlap(bt)),len(t.overlap(p)),len(h.overlap(bt)),len(h.overlap(p)),len(selfpairs(p,[set(x)for x in PF])),len(selfpairs(t,[set(x)for x in TF]))]
rows=[];modified=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update()
 B,BF,_=geom(body);P,PF,PE=geom(pants);T,TF,TE=geom(tunic);H,HF,HE=geom(hem);bt=tree(B,BF);old=count(P,T,H,PF,TF,HF,bt)
 if not sum(old):rows.append({'frame':f,'before':old,'after':old,'changed':False});continue
 Q,_=patch(P,PF,PE,[bt]);V,_=patch(T,TF,TE,[bt,tree(Q,PF)])
 W=carry(T,V,TF,H);W,_=patch(W,HF,HE,[bt,tree(Q,PF)])
 after=count(Q,V,W,PF,TF,HF,bt)
 if sum(after)<sum(old):
  for ob,X in ((pants,Q),(tunic,V),(hem,W)):
   name='Basis' if f==1 else f'Native pose {f:03}';ob.data.shape_keys.key_blocks[name].data.foreach_set('co',X.astype('f').ravel());ob.data.update()
  modified.append(f)
 else:Q,V,W=P,T,H;after=old
 row={'frame':f,'before':old,'after':after,'changed':f in modified,'max_shift_mm':max(float(np.linalg.norm(x-y,axis=1).max()*1000)for x,y in [(Q,P),(V,T),(W,H)])};rows.append(row);print(row,flush=True)
s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
out.write_text(json.dumps({'frames':rows,'modified_frames':modified,'order':['pants/body','tunic/body','tunic/pants','hem/body','hem/pants','pants/self','tunic/self']},indent=2))
