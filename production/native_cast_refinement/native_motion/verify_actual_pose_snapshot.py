"""Render a corrected actual sample using original evaluated geometry.
This is a separate static debug .blend; no animation, no source mutation."""
import bpy,sys,pathlib,numpy as np,json
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];snapshot=pathlib.Path(args[0]);frame=int(args[1]);dest=pathlib.Path(args[2]);data=np.load(snapshot)
s=bpy.context.scene;s.frame_set(frame);bpy.context.view_layer.update()
for name,key in [('fitted choli/tunic','choli'),('connected native woven','sari')]:
 o=next(o for o in s.objects if o.type=='MESH' and name in o.name.lower());ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());pts=data[key];assert len(me.vertices)==len(pts)
 world=ev.matrix_world.copy();pos=np.array([world.inverted()@Vector(v)for v in pts],dtype='f');me.vertices.foreach_set('co',pos.ravel());me.update()
 new=bpy.data.objects.new(o.name+' • corrected evaluated sample',me);s.collection.objects.link(new);new.matrix_world=world;o.hide_render=True;o.hide_viewport=True
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
print('Snapshot saved',frame)
