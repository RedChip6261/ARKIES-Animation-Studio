import bpy,sys,json
from mathutils import Vector
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,str(Path(__file__).resolve().parent))
from true_saree import finish
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
r=next(o for o in col.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render)
p=next(o for o in col.objects if o.name.startswith('Lakshmi master collision reference'))
for mod in r.modifiers:
 if mod.type!='ARMATURE':mod.show_viewport=False
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=r.evaluated_get(dg);m=e.to_mesh()
v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(x.vertices) for x in m.polygons];e.to_mesh_clear()
q=[Vector(x) for x in json.loads(Path(a[0]).read_text())];first=len(v)-len(q)
v[first:]=q
mm=bpy.data.meshes.new('Static CPU cloth settle comparison');mm.from_pydata(v,[],f);mm.update()
o=bpy.data.objects.new('Lakshmi continuous woven CPU settle diagnostic',mm);col.objects.link(o)
for mat in r.data.materials:mm.materials.append(mat)
for f,orig in zip(mm.polygons,r.data.polygons):f.material_index=orig.material_index;f.use_smooth=True
r.hide_render=True;r.hide_viewport=True
finish(o,p,.0023,.010)
bpy.ops.wm.save_as_mainfile(filepath=a[1],compress=True)
