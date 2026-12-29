import bpy,numpy as np,sys,pathlib,hashlib
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene;src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest()
o=next(o for o in s.objects if o.type=='MESH'and o.name.startswith('Native derived choli topology'))
assert not o.modifiers and o.data.shape_keys is None
o['coherent_role']='choli'
d={f:np.load(folder/(f'smooth_rim_full_qa_f{f:03}.npz'))['choli'].copy()for f in range(1,50)}
assert len(o.data.vertices)==len(d[1]);o.data.vertices.foreach_set('co',d[1].ravel());o.data.update()
o.shape_key_add(name='Basis')
for f in range(2,50):
 k=o.shape_key_add(name=f'Native blouse pose {f:03}');k.data.foreach_set('co',d[f].ravel())
 for fr,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=fr)
 k.value=0
for fc in o.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
