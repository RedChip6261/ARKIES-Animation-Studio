"""Reattach actual 88x7 sewn edge tubes to the exact solved 88x190 wrap columns.
Maintain cross-section, rotate original tube to new local tangent, no deletion."""
import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
outer=next(o for o in s.objects if o.get('coherent_role')=='layer_2'and not o.hide_render);source=s.objects[outer['source_object']];source.hide_viewport=False
cuffs=[next(o for o in s.objects if o.get('coherent_role')==k and not o.hide_render)for k in ('layer_0','layer_1')]
edges=[next(o for o in s.objects if 'soft woven wrap edge '+k in o.name.lower()and not o.hide_render)for k in ('0','-1')]
cols=[0,189];caches=[{},{}];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,_,_=geom(source);Q,QF,_=geom(outer);V=V.reshape(88,190,3);Q=Q.reshape(88,190,3);B,BF,_=geom(body);bt=tree(B,BF);ct=[tree(v,ff)for o in cuffs for v,ff,e in [geom(o)]]
 r={'frame':f,'edges':{}}
 for i,(o,col) in enumerate(zip(edges,cols)):
  H,F,E=geom(o);P=H.reshape(88,7,3);S=V[:,col];T=Q[:,col];W=P.copy()
  # Restore the same actual 88x7 sewn trim topology as a stable tube
  # around the corrected native edge. Radius derived from source vertices.
  U=T.copy()
  for _ in range(3):U[1:-1]=.65*U[1:-1]+.175*(U[:-2]+U[2:])
  delta=U-T;length=np.linalg.norm(delta,axis=1);U=T+delta*np.minimum(1.,.0015/np.maximum(length,1e-9))[:,None]
  rad=float(np.median(np.linalg.norm(P-P.mean(1)[:,None,:],axis=2)))
  rad=float(np.clip(rad,.0012,.0017));prior=None
  for k in range(88):
   l=max(0,k-1);u=min(87,k+1);tan=U[u]-U[l];tan/=max(np.linalg.norm(tan),1e-9)
   vv=P[k,0]-P[k].mean(0) if prior is None else prior
   x=vv-tan*np.dot(vv,tan)
   if np.linalg.norm(x)<1e-7:x=np.cross(tan,np.array([1.,0.,0.]) if abs(tan[0])<.8 else np.array([0.,1.,0.]))
   x/=max(np.linalg.norm(x),1e-9);y=np.cross(tan,x)
   if k==0:
    init=P[k,1]-P[k].mean(0)
    sign=1 if np.dot(init,y)>0 else -1
   prior=x
   d0=np.linalg.norm(U[k]-U[l])if k else np.linalg.norm(U[1]-U[0]);d1=np.linalg.norm(U[u]-U[k])if k<87 else d0;rr=min(rad,.27*min(d0,d1))
   A=np.arange(7)*sign*2*np.pi/7
   W[k]=U[k]+rr*(np.cos(A)[:,None]*x+np.sin(A)[:,None]*y)
  W=W.reshape(-1,3);FS=[set(x)for x in F]
  def count(U):
   t=tree(U,F);p=[set(t.overlap(T0))for T0 in [bt]+ct]+[selfpairs(t,FS)];return [len(x)for x in p],p
  before,_=count(H);after,pairs=count(W);best=(sum(after),W.copy(),after)
  for _ in range(18):
   if not sum(after):break
   for U,pp in zip([bt]+ct,pairs[:-1]):
    if pp:W=proj(W,F,E,U,pp,clear=.0015,spread=2)
   after,pairs=count(W)
   if sum(after)<best[0]:best=(sum(after),W.copy(),after)
  _,W,after=best;g=np.linalg.norm((W.reshape(88,7,3).mean(1)-T),axis=1)*1000;rb={'before':before,'after':after,'seam_mean_gap_mm':float(g.mean()),'seam_max_gap_mm':float(g.max())};r['edges'][o.name]=rb;caches[i][f]=W.astype('f')
 rows.append(r);print(r,flush=True)
source.hide_viewport=True
s.frame_set(1);bpy.context.view_layer.update()
for i,o in enumerate(edges):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());m.vertices.foreach_set('co',caches[i][1].ravel());m.update();new=bpy.data.objects.new('Native fitted '+o.name,m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']='edge_'+str(i);new['source_object']=o.name;o.hide_render=True;o.hide_viewport=True
 new.shape_key_add(name='Basis')
 for f in range(2,50):
  k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',caches[i][f].ravel())
  for q,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=q)
  k.value=0
 for fc in new.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role') and not o.hide_render};reopened=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);D={n:geom(o)for n,o in objs.items()};T={n:tree(v,F)for n,(v,F,e)in D.items()};p={}
 for n,(v,F,e) in D.items():
  p[n+'/body']=len(T[n].overlap(bt));p[n+'/self']=len(selfpairs(T[n],[set(x)for x in F]))
  for m in D:
   if m>=n:continue
   if 'edge_'in n and m=='layer_2' or 'edge_'in m and n=='layer_2':continue # intentional sewn trim-parent contact
   p[n+'/'+m]=len(T[n].overlap(T[m]))
 Q=D['layer_2'][0].reshape(88,190,3);gaps={f'edge_{i}':float(np.max(np.linalg.norm(D[f'edge_{i}'][0].reshape(88,7,3).mean(1)-Q[:,cols[i]],axis=1))*1000)for i in range(2)}
 r={'frame':f,'contacts':p,'seam_max_gap_mm':gaps};reopened.append(r);print('REOPEN',r,flush=True)
out.write_text(json.dumps({'fit':rows,'reopened':reopened,'scope':'actual independent sewn edge/body/cuff/self and parent support, no garment approval'},indent=2))
