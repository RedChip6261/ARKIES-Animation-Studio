import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);out=pathlib.Path(a[1]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());bl=next(o for o in s.objects if o.get('coherent_role')and'choli/tunic'in o.name.lower());cord=next(o for o in s.objects if 'antidote cord'in o.name.lower());pend=next(o for o in s.objects if 'antidote pendant'in o.name.lower());s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(cord);P,PF,_=geom(pend);C=V.reshape(170,10,3).mean(1);pt=tree(P,PF);anchor=int(np.argmin([pt.find_nearest(Vector(c))[3] for c in C]));print('pendant anchor',anchor,flush=True)
rows=[];cache=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(cord);B,BF,_=geom(body);G,GF,_=geom(bl);P,PF,_=geom(pend);obs=[tree(B,BF),tree(G,GF)];R=V.reshape(170,10,3);C=R.mean(1);rad=float(np.median(np.linalg.norm(R-C[:,None,:],axis=2)));rad=float(np.clip(rad,.0011,.0024));U=C.copy()
 # project to closest real chest/neck/clothing surface, not generic body ellipsoid.
 def project(Q):
  Z=Q.copy()
  for i,p in enumerate(Q):
   if min((i-anchor)%170,(anchor-i)%170)<4:continue
   candidates=[t.find_nearest(Vector(p)) for t in obs];h,n,j,d=min(candidates,key=lambda x:x[3]);h=np.array(h);d0=p-h;L=np.linalg.norm(d0);n=np.array(n);direction=d0/max(L,1e-9)
   if np.dot(direction,n)<0:direction=n
   Z[i]=h+direction*(rad+.0020)
  return Z
 U=project(U)
 for _ in range(5):U=project(.5*U+.25*np.roll(U,1,axis=0)+.25*np.roll(U,-1,axis=0))
 # preserve pendant contact around actual nearest row and fade to supported neck.
 for i in range(170):
  d=min((i-anchor)%170,(anchor-i)%170);w=np.clip(d/7,0,1);U[i]=C[i]*(1-w)+U[i]*w
 W=np.zeros_like(R)
 for i in range(170):
  tan=U[(i+1)%170]-U[(i-1)%170];tan/=max(np.linalg.norm(tan),1e-9);x=R[i,0]-C[i];x-=tan*np.dot(x,tan)
  if np.linalg.norm(x)<1e-7:x=np.cross(tan,np.array([0,0,1.]))
  x/=max(np.linalg.norm(x),1e-9);y=np.cross(tan,x);sg=1 if np.dot(R[i,1]-C[i],y)>0 else -1;rr=min(rad,.24*min(np.linalg.norm(U[(i+1)%170]-U[i]),np.linalg.norm(U[(i-1)%170]-U[i])));A=np.arange(10)*sg*2*np.pi/10;W[i]=U[i]+rr*(np.cos(A)[:,None]*x+np.sin(A)[:,None]*y)
 W=W.reshape(-1,3);T=tree(W,F);contacts=[len(T.overlap(t))for t in obs]+[len(selfpairs(T,[set(x)for x in F]))];oldT=tree(V,F);row={'frame':f,'before':[len(oldT.overlap(t))for t in obs]+[len(selfpairs(oldT,[set(x)for x in F]))],'after':contacts,'old_max_support_gap_mm':float(max(min(t.find_nearest(Vector(p))[3]for t in obs)for p in C)*1000),'new_max_support_gap_mm':float(max(min(t.find_nearest(Vector(p))[3]for t in obs)for p in U)*1000),'pendant_anchor_delta_mm':float(np.linalg.norm(U[anchor]-C[anchor])*1000)};rows.append(row);cache.append(W.astype('f'));print(row,flush=True)
s.frame_set(1);bpy.context.view_layer.update();ev=cord.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());m.vertices.foreach_set('co',cache[0].ravel());m.update();new=bpy.data.objects.new('Native supported Vishakha antidote cord',m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']='cord';cord.hide_render=True;cord.hide_viewport=True;new.shape_key_add(name='Basis')
for f in range(2,50):
 k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',cache[f-1].ravel())
 for q,v in ((f-1,0),(f,1),(f+1,0)):k.value=v;k.keyframe_insert('value',frame=q)
 k.value=0
for fc in new.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
out.write_text(json.dumps({'rows':rows,'scope':'trial cord fit; independent reopen required before acceptance'},indent=2))
