import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);role=a[2];s=bpy.context.scene;src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest()
names=json.load(open(folder/'layer_qa.json'))['layer_names'];spec=[(s.objects[n],f'layer_{i}','layer_qa') for i,n in enumerate(names)]
if role=='attendant':spec.append((next(o for o in s.objects if 'hem woven border' in o.name.lower()),'hem','hem_qa'))
s.frame_set(1);bpy.context.view_layer.update()
for obj,key,stem in spec:
 ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
 def load(f):return np.load(folder/f'{stem}_f{f:03}.npz')[key]
 q=load(1);assert len(q)==len(m.vertices);m.vertices.foreach_set('co',q.astype('f').ravel());m.update();new=bpy.data.objects.new('Native coherent '+obj.name,m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['source_object']=obj.name;new['coherent_role']=key;obj.hide_render=True;obj.hide_viewport=True
 new.shape_key_add(name='Basis')
 for f in range(2,50):
  k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',load(f).astype('f').ravel())
  for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
  k.value=0
 for fc in new.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 print('ASSEMBLED',obj.name,key,len(m.vertices),flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
