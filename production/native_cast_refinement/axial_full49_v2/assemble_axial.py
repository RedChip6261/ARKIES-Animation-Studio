"""Editable native 49-frame actual robe/outer garment caches, original rig retained."""
import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];root=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);role=a[2];s=bpy.context.scene;src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest()
s.frame_set(1);bpy.context.view_layer.update()
objs=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
lower=next(o for o in objs if 'single lower robe circumference'in o.name.lower()or'continuous axial quad skirt'in o.name.lower());outer=[o for o in objs if o!=lower and any(x in o.name.lower()for x in ('woven continuous sash','single continuous shoulder-to-back drape','continuous shoulder and rear fabric','fitted cloth belt'))]
spec=[(lower,'lower')]+[(o,'outer_'+str(i)) for i,o in enumerate(outer)]
def load(f,key):
 if role=='king':
  return np.load(root/(f'hull_qa_f{f:03}.npz' if key=='lower' else f'sash_f{f:03}.npz'))['lower' if key=='lower' else 'sash']
 return np.load(root/f'overlay_qa_f{f:03}.npz')[key]
for obj,key in spec:
 ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
 coords=load(1,key);assert len(m.vertices)==len(coords);m.vertices.foreach_set('co',coords.astype('f').ravel());m.update()
 new=bpy.data.objects.new('Native coherent '+obj.name,m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);obj.hide_render=True;obj.hide_viewport=True
 new['source_object']=obj.name;new['coherent_role']=key;new.shape_key_add(name='Basis')
 for f in range(2,50):
  k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',load(f,key).astype('f').ravel())
  for q,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=q)
  k.value=0
 for fc in new.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 print('assembled',key,len(m.vertices),flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
