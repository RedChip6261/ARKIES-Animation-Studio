"""Distinct simian anatomy sculpt: fused continuous body from sculptable primitives,
then voxel remesh and smoothing; no human body topology for cub."
"""
import bpy, numpy as np, json, math, pathlib
from mathutils import Vector
D=pathlib.Path(__file__).resolve().parents[1]/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
parts=[]
def uv(name,ctr,scale):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=ctr);o=bpy.context.object;o.name=name;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);parts.append(o);return o
def seg(name,a,b,r1,r2=None):
 a=Vector(a);b=Vector(b);o=uv(name,(a+b)/2,(r1,r2 or r1,(b-a).length*.55+r1*.35));o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=False,rotation=True,scale=False)
# Low seated young monkey: long arms, short bent hind legs, sloped spine, broad paunch.
uv('thorax',[0,.007,.155],[.060,.059,.076]);uv('pelvis',[0,.026,.096],[.068,.061,.052]);uv('abdomen',[0,-.004,.114],[.059,.060,.057])
uv('neck',[0,-.014,.217],[.040,.038,.040])
# Skull with projecting simian oval muzzle and egg-shaped cranium, no generic human skull.
uv('cranium',[0,-.001,.296],[.071,.064,.075]);uv('mandibular muzzle',[0,-.046,.267],[.045,.038,.034])
# long forelimbs gently curve forward with five blunt paws; bent thighs and feet.
for side in [-1,1]:
 sh=[side*.055,.0,.192];el=[side*.070,-.025,.105];wr=[side*.097,-.067,.043]
 uv('shoulder',sh,[.028,.029,.034]);seg('upper arm',sh,el,.026,.026);seg('forearm',el,wr,.019,.021)
 uv('hand palm',wr,[.023,.021,.017])
 for k in range(4):
  x=side*(.087+.008*k);seg('finger',[x,-.069,.038],[x+side*.004,-.092-.005*k,.020],.0063,.0063)
 seg('thumb',[side*.079,-.065,.048],[side*.068,-.084,.035],.008,.007)
 hip=[side*.041,.028,.108];knee=[side*.067,-.039,.062];ank=[side*.059,-.006,.020]
 seg('folded thigh',hip,knee,.035,.033);seg('curved shin',knee,ank,.023,.024)
 uv('simian foot',[side*.061,-.032,.018],[.028,.043,.016])
 for k in range(4):uv('toe',[side*(.042+.009*k),-.069,.016],[.0065,.017,.0085])
 uv('opposable toe',[side*.037,-.048,.020],[.011,.025,.011])
# Tail physically fused with lower sacrum, circular pigtail curl behind.
points=[(0,.073,.095),(0,.111,.096),(.007,.153,.114),(.019,.184,.145),(.035,.197,.184),(.047,.181,.210),(.054,.149,.215),(.049,.125,.198),(.037,.128,.176),(.028,.148,.171)]
for i,(a,b)in enumerate(zip(points,points[1:])):seg('prehensile tail',a,b,.015*(1-.045*i),.014*(1-.04*i))
# fuse geometrically into one editable skin surface.
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();o=bpy.context.object;o.name='Chinni • connected simian sculpt'
o.data.remesh_voxel_size=.0018;bpy.ops.object.voxel_remesh()
mod=o.modifiers.new('Organic relaxed surface','SMOOTH');mod.factor=1;mod.iterations=7;bpy.ops.object.modifier_apply(modifier=mod.name)
# Save exact sculpt base before attempting quad retopology; no assumption of pass.
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Chinni_sculpt_base.blend'),compress=True)
try:
 bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,target_faces=9000)
except RuntimeError as e:print('quadriflow fail',repr(e))
# export contiguous quads separately; C++ and Blender share the same surface.
p=np.array([tuple(o.matrix_world@v.co)for v in o.data.vertices],np.float32)
fs=[list(f.vertices)for f in o.data.polygons]
np.savez_compressed(D/'chinni_body.npz',p=p);json.dump(fs,open(D/'chinni_body_faces.json','w'))
print('CHINNI_NATIVE',len(p),len(fs),sum(len(f)==4 for f in fs),flush=True)
