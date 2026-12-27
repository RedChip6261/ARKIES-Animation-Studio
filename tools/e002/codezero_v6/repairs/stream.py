"""E002, secure the fluid contact for f27–62 only. Work on a copy."""
import bpy,hashlib,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(bpy.data.filepath)=='e3be3ad621c43863a637cf8e95355ebd75cec018279e7cd593dc663f159fe2db'
dest=Path(sys.argv[-1]).resolve()
s=bpy.context.scene
def points(o):return [o.matrix_world@v.co for v in o.data.vertices]
def obj(n):return bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get())
def mesh(o):return BVHTree.FromPolygons(points(o),[p.vertices[:] for p in o.data.polygons if p.area>1e-12])
name='Actual buttermilk from pitcher spout'
o=bpy.data.objects[name];keys=o.data.shape_keys.key_blocks
assert len(o.data.vertices)==210 and len(keys)==97
# The end face lies 0.28 mm beneath the free surface. Preserve the emitter at the other end.
rows=[]
for f in range(27,63):
 s.frame_set(f)
 p=keys['Native liquid %03d'%f];assert abs(p.value-1)<1e-6
 cup=obj('Buttermilk cup');milk=obj('Buttermilk inside cup')
 inv=cup.matrix_world.inverted()
 level=(inv@points(milk)[0]).z
 local=[inv@q for q in points(obj(name))]
 assert min(range(len(local)),key=lambda i:local[i].z)>=200
 gap=(min(v.z for v in local)-level)*1000
 assert 0.5<gap<1.02
 correction=(o.matrix_world.inverted()@cup.matrix_world).to_3x3()@Vector((0,0,-.00128))
 for j in range(170,210):
  u=(j//10-16)/4
  p.data[j].co+=correction*(u*u*(3-2*u))
 rows.append({'frame':f,'old_mm':gap})
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
s=bpy.context.scene
for r in rows:
 s.frame_set(r['frame']);cup=obj('Buttermilk cup');milk=obj('Buttermilk inside cup')
 inv=cup.matrix_world.inverted();level=(inv@points(milk)[0]).z
 st=obj(name);tip=[inv@q for q in points(st)[-10:]]
 r.update(min_depth_mm=1000*(level-max(v.z for v in tip)),max_depth_mm=1000*(level-min(v.z for v in tip)),wall_pairs=len(mesh(st).overlap(mesh(cup))),surface_pairs=len(mesh(st).overlap(mesh(milk))))
 assert 0<r['min_depth_mm']<r['max_depth_mm']<.70 and r['wall_pairs']==0 and r['surface_pairs']>0,r
Path('evidence/continuity/stream.json').write_text(json.dumps(dict(output_sha256=sha(dest),rows=rows),indent=2))
print('PASS',len(rows),min(r['min_depth_mm'] for r in rows),max(r['max_depth_mm'] for r in rows))
