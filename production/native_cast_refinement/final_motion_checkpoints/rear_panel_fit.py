import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs,lapfun,proj
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower())
top=next(o for o in s.objects if o.type=='MESH'and'smoothly tailored collar and sleeves'in o.name.lower())
tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1')
panel=next(o for o in s.objects if 'continuous shoulder and rear fabric'in o.name and not o.hide_render)
s.frame_set(1);bpy.context.view_layer.update();m=bpy.data.meshes.new_from_object(panel.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
V,F,E=geom(panel);assert len(V)==3072;PF=[f for f in F if max(f)<1728];EF=E[np.max(E,axis=1)<1728];PFS=[set(f)for f in PF];lap=lapfun(EF,1728)
# Preserve original mesh, native strip material and both separately sewn gold piping components.
rows=[];frames=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(panel);R=V[:1728].reshape(96,18,3);Tobs=[tree(q,fs)for o in (body,top,tunic)for q,fs,e in [geom(o)]]
 def count(Q):
  T=tree(Q,PF);p=[set(T.overlap(t))for t in Tobs]+[selfpairs(T,PFS)];return list(map(len,p)),p
 old,_=count(R.reshape(-1,3))
 # Restore ordered, gently rounded cross-sections rather than pinched or folded ribbon.
 C=R.mean(1);edge=R[:,-1]-R[:,0];width=np.linalg.norm(edge,axis=1);U=edge/np.maximum(width,1e-8)[:,None];d=R-C[:,None,:];x=(d*U[:,None,:]).sum(2);res=d-x[:,:,None]*U[:,None,:]
 u=np.linspace(-.5,.5,18);lin=width[:,None]*u[None,:]
 Q=C[:,None,:]+U[:,None,:]*lin[:,:,None]+res*.55
 # Smooth actual cloth station tangent and add one controlled natural crease ridge across width.
 for _ in range(2):Q[1:-1]=.68*Q[1:-1]+.16*Q[:-2]+.16*Q[2:]
 # The center stays derived from the exact current native pose. Support direction follows
 # front-to-shoulder-to-rear wrap, not camera or arbitrary distance.
 angles=np.clip((np.arange(96)-38)/19,0,1)*math.pi
 directions=np.stack((np.zeros(96),-np.cos(angles),np.sin(angles)),1)
 supports=np.zeros_like(Q)
 for i in range(96):
  n=directions[i]
  for j in range(18):
   p=Q[i,j];org=Vector(p+n*.065);direction=Vector(-n)
   h=[t.ray_cast(org,direction,.13)[0]for t in Tobs]
   dists=[np.dot(np.array(v)-p,n)for v in h if v is not None]
   if dists:
    # Keep a small sewn clearance, not a thick floating slab; gradual fold away from underlying cloth.
    fold=.0016*(.5+.5*math.cos(j*math.pi/8))*math.sin(math.pi*i/95)**2
    shift=np.clip(max(dists)+.003+fold,-.022,.038)
    supports[i,j]=n*shift
 for _ in range(3):
  supports[1:-1]=.65*supports[1:-1]+.175*supports[:-2]+.175*supports[2:]
  supports[:,1:-1]=.72*supports[:,1:-1]+.14*supports[:,:-2]+.14*supports[:,2:]
 Q=(Q+supports).reshape(-1,3)
 # Resolve residual contact locally while keeping woven width and anchor continuity.
 W=Q.copy();best=(10**9,None,None)
 for it in range(28):
  c,p=count(W)
  if sum(c)<best[0]:best=(sum(c),W.copy(),c)
  if not sum(c):break
  # Use outward support specific to row; local tangential correction against fabric/body.
  for k,t in enumerate(Tobs):
   if not p[k]:continue
   mask=np.zeros(len(W))
   for i,j in p[k]:mask[list(PF[i])]=1
   for _ in range(2):mask=np.maximum(mask,.67*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
   W+=.0018*np.repeat(directions,18,axis=0)*mask[:,None]
  if p[-1]:
   mask=np.zeros(len(W))
   for i,j in p[-1]:mask[list(PF[i])+list(PF[j])]=1
   for _ in range(2):mask=np.maximum(mask,.65*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
   W+=.3*(lap(W)-W)*mask[:,None]
 _,W,cnt=best;RR=W.reshape(96,18,3)
 # Sew both original 7-vertex tube components exactly to the evaluated cloth edge.
 trim=[]
 for off,col in ((1728,0),(2400,17)):
  oldr=V[off:off+672].reshape(96,7,3);oldc=oldr.mean(1);r0=float(np.median(np.linalg.norm(oldr-oldc[:,None,:],axis=2)))
  C=RR[:,col];tan=np.gradient(C,axis=0);tan/=np.maximum(np.linalg.norm(tan,axis=1),1e-8)[:,None]
  normal=directions-np.sum(directions*tan,axis=1)[:,None]*tan;normal/=np.maximum(np.linalg.norm(normal,axis=1),1e-8)[:,None];sec=np.cross(tan,normal)
  span=np.linalg.norm(np.gradient(C,axis=0),axis=1);r=np.minimum(r0,.30*span);r=np.maximum(r,.0003)
  angle=np.arange(7)*2*math.pi/7
  t=C[:,None,:]+r[:,None,None]*(np.cos(angle)[None,:,None]*normal[:,None,:]+np.sin(angle)[None,:,None]*sec[:,None,:])
  trim.append(t.reshape(-1,3))
 A=np.vstack([W,*trim]);frames.append(A);TR=[]
 for off in (1728,2400):
  fff=[q for q in F if min(q)>=off and max(q)<off+672];tt=tree(A,fff);TR.append([len(tt.overlap(t))for t in Tobs]+[len(selfpairs(tt,[set(x)for x in fff]))])
 rows.append({'frame':f,'panel_before':old,'panel_after':cnt,'trim_after':TR,'max_move_mm':float(np.linalg.norm(A-V,axis=1).max()*1000),'median_move_mm':float(np.median(np.linalg.norm(A-V,axis=1))*1000)})
 print(rows[-1],flush=True)
s.frame_set(1);m.vertices.foreach_set('co',frames[0].astype('f').ravel());m.update();new=bpy.data.objects.new('Native supported shoulder and rear fabric with sewn edging',m);new.matrix_world=Matrix.Identity(4);s.collection.objects.link(new);new['coherent_role']='supported_rear_panel';new['source_object']=panel.name;panel.hide_render=True;panel.hide_viewport=True
new.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0.
for fc in new.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());top=next(o for o in s.objects if o.type=='MESH'and'smoothly tailored collar and sleeves'in o.name.lower());tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');panel=next(o for o in s.objects if o.get('coherent_role')=='supported_rear_panel');qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(panel);ts=[tree(q,fs)for o in (body,top,tunic)for q,fs,e in [geom(o)]];c={}
 for name,lo,hi in [('panel',0,1728),('trim0',1728,2400),('trim1',2400,3072)]:
  fs=[q for q in F if min(q)>=lo and max(q)<hi];T=tree(V,fs);c[name]=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,[set(q)for q in fs]))]
 qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa,'scope':'panel and both trim against body/top/tunic and respective self; intentional sewn panel/trim and belt tuck excluded'},indent=2))
