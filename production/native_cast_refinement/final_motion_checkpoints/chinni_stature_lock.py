import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();objects=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
P=np.concatenate([geom(o)[0]for o in objects]);low=float(P[:,2].min());high=float(P[:,2].max());h=high-low;scale=.42/h
S=Matrix.Diagonal((scale,scale,scale,1));S.translation.z=-low*scale
# The whole native rig and visible/retained source geometry share one rigid world transform. All animation keys remain unchanged.
targets=[o for o in s.objects if o.type in ('MESH','ARMATURE')];old={o.name:o.matrix_world.copy()for o in targets}
for o in targets:o.matrix_world=S@old[o.name]
bpy.context.view_layer.update();P=np.concatenate([geom(o)[0]for o in objects]);h2=float(np.ptp(P[:,2]));assert abs(h2-.42)<1e-5,(h,h2)
dest=pathlib.Path(sys.argv[-1]);bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'before_mm':h*1000,'after_mm':h2*1000,'scale':scale,'floor_min_mm':float(P[:,2].min()*1000)},indent=2));print(h,h2,scale)
