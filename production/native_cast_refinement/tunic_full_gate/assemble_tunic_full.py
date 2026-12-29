"""Bake exact native V4 lower garment + hem poses into separate editable source."""
import bpy,numpy as np,sys,pathlib,hashlib
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene;src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest()
for prefix,role,stem in [('physically separated leg fabric','layer_0','layer_qa'),('flared continuous woven tunic','layer_1','layer_qa'),('hem woven border','hem','hem_qa')]:
 s.frame_set(1);bpy.context.view_layer.update();o=next(o for o in s.objects if prefix in o.name.lower());e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
 d={f:np.load(folder/(stem+f'_f{f:03}.npz'))[role].copy()for f in range(1,50)}
 assert len(me.vertices)==len(d[1]);me.vertices.foreach_set('co',d[1].ravel());me.update();new=bpy.data.objects.new('Native repaired '+role,me);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']=role;new['original_source_object']=o.name;o.hide_render=True;o.hide_viewport=True
 new.shape_key_add(name='Basis')
 for f in range(2,50):
  k=new.shape_key_add(name=f'Native pose {f:03}');k.data.foreach_set('co',d[f].ravel())
  for fr,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=fr)
  k.value=0
 for fc in new.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
