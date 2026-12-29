import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower()and o.type=='MESH')
top=next(o for o in s.objects if 'smoothly tailored collar and sleeves'in o.name.lower())
pipe=next(o for o in s.objects if 'embossed chest piping'in o.name.lower())
plates=[o for o in s.objects if 'curved shoulder gold plate'in o.name.lower()]
s.frame_set(1);bpy.context.view_layer.update();m=bpy.data.meshes.new_from_object(pipe.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());frames=[];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(pipe);assert len(V)==936;B,BF,_=geom(body);bt=tree(B,BF);G,GF,_=geom(top);gt=tree(G,GF);pt=[tree(q,fs)for o in plates for q,fs,e in [geom(o)]];ts=[bt,gt,*pt];old=tree(V,F);W=V.copy();bind=[]
 for k in range(2):
  P=V[k*468:(k+1)*468].reshape(52,9,3);C=P.mean(1);r0=float(np.median(np.linalg.norm(P-C[:,None,:],axis=2)))
  C0=C.copy();direction=np.array([0.,-1.,0.])
  # Follow exact authored chest piping trajectory in X/Z; seat each station on the corresponding
  # native shirt or real shoulder plate. Both endpoints stay aligned with original design.
  for i,p in enumerate(C):
   org=Vector(p+direction*.08);d=Vector(-direction);hits=[T.ray_cast(org,d,.18)[0]for T in ts];candidate=[v for v in hits if v is not None]
   if candidate:
    hit=min(candidate,key=lambda h:h.y)
    C[i,1]=hit.y-r0-.0009
  for _ in range(2):C[1:-1,1]=.70*C[1:-1,1]+.15*C[:-2,1]+.15*C[2:,1]
  tan=np.gradient(C,axis=0);tan/=np.maximum(np.linalg.norm(tan,axis=1),1e-8)[:,None];n=direction-np.sum(direction*tan,axis=1)[:,None]*tan;n/=np.maximum(np.linalg.norm(n,axis=1),1e-8)[:,None];sec=np.cross(tan,n);span=np.linalg.norm(np.gradient(C,axis=0),axis=1);rad=np.minimum(r0,.30*span);rad=np.maximum(rad,.0004)
  ang=np.arange(9)*2*math.pi/9;Q=C[:,None,:]+rad[:,None,None]*(np.cos(ang)[None,:,None]*n[:,None,:]+np.sin(ang)[None,:,None]*sec[:,None,:])
  W[k*468:(k+1)*468]=Q.reshape(-1,3);bind.append(float(np.median(np.abs(C[:,1]-C0[:,1]))*1000))
 # Local whole-ring outward correction avoids clipping into skin or fabric.
 fs=[set(q)for q in F]
 for it in range(20):
  T=tree(W,F);p=set(T.overlap(bt))|set(T.overlap(gt))
  if not p:break
  ids=set(i//9 for x,y in p for i in F[x]);mask=np.zeros(104)
  for i in ids:mask[i]=1
  for _ in range(2):
   for a0,a1 in ((0,52),(52,104)):
    z=mask[a0:a1].copy();mask[a0+1:a1-1]=np.maximum(z[1:-1],.65*np.maximum(z[:-2],z[2:]))
  W[:,1]-=.0018*np.repeat(mask,9)
 T=tree(W,F);c=[len(T.overlap(bt)),len(T.overlap(gt)),len(selfpairs(T,fs))];frames.append(W);rows.append({'frame':f,'before':[len(old.overlap(bt)),len(old.overlap(gt)),len(selfpairs(old,fs))],'after':c,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000),'median_anchor_motion_mm':bind});print(rows[-1],flush=True)
s.frame_set(1);m.vertices.foreach_set('co',frames[0].astype('f').ravel());m.update();new=bpy.data.objects.new('Native physically supported royal chest embroidery',m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']='chest_piping';new['source_object']=pipe.name;pipe.hide_render=True;pipe.hide_viewport=True;new.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
for fc in new.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;pipe=next(o for o in s.objects if o.get('coherent_role')=='chest_piping');body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower()and o.type=='MESH');top=next(o for o in s.objects if 'smoothly tailored collar and sleeves'in o.name.lower());qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(pipe);T=tree(V,F);c=[len(T.overlap(tree(v,fs)))for o in (body,top)for v,fs,e in [geom(o)]]+[len(selfpairs(T,[set(q)for q in F]))];qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa,'scope':'body/shirt/self; shoulder plate deliberate attachments excluded'},indent=2))
