import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower() and o.type=='MESH');top=next(o for o in s.objects if 'smoothly tailored collar and sleeves'in o.name.lower());trim=next(o for o in s.objects if o.get('coherent_role')=='collar_cuff_trim')
s.frame_set(1);bpy.context.view_layer.update();m=bpy.data.meshes.new_from_object(top.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());frames=[];trframes=[];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(top);B,BF,_=geom(body);bt=tree(B,BF);FS=[set(x)for x in F];T=tree(V,F);before=len(T.overlap(bt));W=V.copy();old=T
 for it in range(18):
  T=tree(W,F);p=set(T.overlap(bt))
  if not p:break
  W=proj(W,F,E,bt,p,clear=.002,spread=3)
 T=tree(W,F);cnt=[len(T.overlap(bt)),len(selfpairs(T,FS))]
 # Follow native attached piping with actual local cloth vertex displacement, interpolation on
 # nearest source garment triangle vertices. Move full ring uniformly to preserve section.
 TR,TF,TE=geom(trim);Q=TR.reshape(-1,8,3);cent=Q.mean(1);d=W-V;X=Q.copy()
 for i,c in enumerate(cent):
  hit,no,face,dist=old.find_nearest(Vector(c))
  if hit is None:continue
  ids=np.array(F[face]);dd=np.linalg.norm(V[ids]-np.array(hit),axis=1);w=1/np.maximum(dd,.0001)**2;w/=w.sum();delta=(d[ids]*w[:,None]).sum(0);X[i]+=delta
 X=X.reshape(-1,3);tt=tree(X,TF);tc=[len(tt.overlap(bt)),len(selfpairs(tt,[set(q)for q in TF]))]
 if any(tc): X=TR.copy();tt=tree(X,TF);tc=[len(tt.overlap(bt)),len(selfpairs(tt,[set(q)for q in TF]))]
 frames.append(W);trframes.append(X);rows.append({'frame':f,'body_before':before,'top_after':cnt,'trim_after':tc,'max_top_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000),'max_trim_move_mm':float(np.linalg.norm(X-TR,axis=1).max()*1000)});print(rows[-1],flush=True)
s.frame_set(1);m.vertices.foreach_set('co',frames[0].astype('f').ravel());m.update();new=bpy.data.objects.new('Native fitted child collar and sleeves',m);new.matrix_world=Matrix.Identity(4);s.collection.objects.link(new);new['coherent_role']='supported_child_top';new['source_object']=top.name;top.hide_render=True;top.hide_viewport=True;new.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
for fc in new.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
for f,W in enumerate(trframes,1):
 name='Basis'if f==1 else f'Native cloth pose {f:03}';trim.data.shape_keys.key_blocks[name].data.foreach_set('co',W.astype('f').ravel())
trim.data.update();s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower() and o.type=='MESH');top=next(o for o in s.objects if o.get('coherent_role')=='supported_child_top');trim=next(o for o in s.objects if o.get('coherent_role')=='collar_cuff_trim');qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);c={}
 for n,o in [('top',top),('trim',trim)]:
  V,F,E=geom(o);T=tree(V,F);c[n]=[len(T.overlap(bt)),len(selfpairs(T,[set(x)for x in F]))]
 qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa},indent=2))
