"""Build editable native 49-pose garment and accessory animation from
actual collision-solved meshes, preserving source rig and original garments."""
import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs
args=sys.argv[sys.argv.index('--')+1:]
folder=pathlib.Path(args[0]);dest=pathlib.Path(args[1]);scene=bpy.context.scene
src=pathlib.Path(bpy.data.filepath);source_sha=hashlib.sha256(src.read_bytes()).hexdigest()
data={}
for f in range(scene.frame_start,scene.frame_end+1):
 p=list(folder.rglob(f'*_f{f:03}.npz'));assert len(p)==1,(f,p)
 with np.load(p[0]) as d:data[f]={k:d[k].copy()for k in ('choli','sari','case','strap')}
spec=[('fitted choli/tunic','choli'),('connected native woven','sari'),('hip scroll case strap','strap'),('hip scroll case','case')]
objs={}
scene.frame_set(1);bpy.context.view_layer.update()
for name,key in spec:
 o=next(o for o in scene.objects if o.type=='MESH'and name in o.name.lower() and (key!='case' or 'strap' not in o.name.lower()))
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
 assert len(me.vertices)==len(data[1][key])
 me.vertices.foreach_set('co',data[1][key].ravel());me.update()
 new=bpy.data.objects.new('Coherent native '+key,me)
 scene.collection.objects.link(new);new.matrix_world=Matrix.Identity(4)
 o.hide_render=True;o.hide_viewport=True;new['source_object']=o.name;new['coherent_role']=key
 new.shape_key_add(name='Basis')
 for f in range(2,scene.frame_end+1):
  k=new.shape_key_add(name=f'Native cloth pose {f:03}')
  k.data.foreach_set('co',data[f][key].ravel())
  for frame,value in ((f-1,0.),(f,1.),(f+1,0.)):
   k.value=value;k.keyframe_insert(data_path='value',frame=frame)
  k.value=0
 action=new.data.shape_keys.animation_data.action
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 objs[key]=new
scene.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==source_sha
print('Native mesh cache authored',[(k,len(o.data.vertices),len(o.data.shape_keys.key_blocks))for k,o in objs.items()],flush=True)
# Actual scene is independently reopened in the gate below.

