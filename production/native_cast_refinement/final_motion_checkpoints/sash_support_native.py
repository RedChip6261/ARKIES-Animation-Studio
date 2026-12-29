import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'connected cc0 body'in o.name.lower())
lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0')
torso=next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render)
sash=next(o for o in s.objects if o.name=='Woven continuous sash')
src=pathlib.Path(bpy.data.filepath);hash0=hashlib.sha256(src.read_bytes()).hexdigest()
s.frame_set(1);bpy.context.view_layer.update()
m=bpy.data.meshes.new_from_object(sash.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
frames=[];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update()
 V,F,E=geom(sash);R=V.reshape(16,128,3);FS=[set(x)for x in F]
 C=np.median(R[:,:,:2].reshape(-1,2),axis=0);D=R[:,:,:2]-C;theta=np.arctan2(D[:,:,1],D[:,:,0])
 sign=np.sign(np.median(np.angle(np.exp(1j*(np.roll(theta,-1,1)-theta)))))
 k=np.arange(128)*sign*2*np.pi/128;phase=np.angle(np.mean(np.exp(1j*(theta-k[None,:]))));angle=k+phase;U=np.stack((np.cos(angle),np.sin(angle)),axis=1)
 z0=R[:,:,2].mean(1); # preserve measured native waistband center + width, guarantee ordered rows
 zz=np.linspace(z0[0],z0[-1],16)[:,None]+.35*(R[:,:,2]-z0[:,None])
 # monotone z ensures no folded edge inversion
 if z0[-1]>z0[0]:
  for j in range(1,16):zz[j]=np.maximum(zz[j],zz[j-1]+.0005)
 else:
  for j in range(1,16):zz[j]=np.minimum(zz[j],zz[j-1]-.0005)
 ts=[tree(v,fs) for o in (body,lower,torso) for v,fs,e in [geom(o)]]
 oldtree=tree(V,F);old=[len(oldtree.overlap(t))for t in ts]+[len(selfpairs(oldtree,FS))]
 rr=np.zeros((16,128));support=np.zeros_like(rr)
 # actual ray-cast from outside supporting both body and its true underlying garment
 for j in range(16):
  for i,u in enumerate(U):
   localrad=max(.025,float(np.linalg.norm(D[j,i]))); reach=localrad+.045; org=Vector((C[0]+u[0]*reach,C[1]+u[1]*reach,zz[j,i]));direction=Vector((-u[0],-u[1],0))
   hit=[T.ray_cast(org,direction,reach)[0]for T in ts]
   support[j,i]=max([np.dot(np.array(h)[:2]-C,u)for h in hit if h is not None]or[0])
 # original woven wrinkle profile, smoothed and supported, with controlled 2mm minimum clearance
 raw=(D*U[None,:,:]).sum(2)
 for _ in range(3):raw=.60*raw+.20*np.roll(raw,1,1)+.20*np.roll(raw,-1,1)
 best=(10**9,None,None)
 for clear in (.003,.005,.008,.012):
  rr=np.maximum(raw,support+clear)
  for _ in range(4):
   sr=.62*rr+.19*np.roll(rr,1,1)+.19*np.roll(rr,-1,1)
   sr[1:-1]=.70*sr[1:-1]+.15*sr[:-2]+.15*sr[2:]
   rr=np.maximum(sr,support+clear)
  W=np.concatenate((C+rr[:,:,None]*U[None,:,:],zz[:,:,None]),axis=2).reshape(-1,3)
  T=tree(W,F);cnt=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,FS))]
  if sum(cnt)<best[0]:best=(sum(cnt),W,cnt)
  if not sum(cnt):break
 _,W,cnt=best;frames.append(W);rows.append({'frame':f,'before':old,'after':cnt,'max_mm':float(np.linalg.norm(W-V,axis=1).max()*1000),'median_support_gap_mm':float(np.median(rr-support)*1000)})
 print(rows[-1],flush=True)
s.frame_set(1);m.vertices.foreach_set('co',frames[0].astype('f').ravel());m.update()
new=bpy.data.objects.new('Native supported woven waist sash',m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['source_object']=sash.name;new['coherent_role']='waist_sash'
sash.hide_render=True;sash.hide_viewport=True;new.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0.
for fc in new.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==hash0
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'connected cc0 body'in o.name.lower());lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');torso=next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render);sash=next(o for o in s.objects if o.get('coherent_role')=='waist_sash')
qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(sash);T=tree(V,F);ts=[tree(v,fs)for o in (body,lower,torso)for v,fs,e in [geom(o)]]
 cnt=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,[set(x)for x in F]))];qa.append({'frame':f,'contacts':cnt})
 print('REOPEN',f,cnt,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'source_sha':hash0,'result_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'scopes':['body','lower','torso','self'],'frames':rows,'reopened':qa},indent=2))
