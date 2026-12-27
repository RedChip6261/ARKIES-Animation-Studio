from pathlib import Path
import bpy,json
from mathutils import Vector
P=Path.cwd()
bpy.ops.wm.open_mainfile(filepath=str(P/'ARKIES_Props_Independent_Scenes.blend'))
sc=next(s for s in bpy.data.scenes if s.name.startswith('P018'))
bpy.context.window.scene=sc
bpy.context.view_layer.update()
col=bpy.data.collections['PROP_P018'];dg=bpy.context.evaluated_depsgraph_get()
points=[];rows=[]
for o in col.objects:
    if o.type not in ('MESH','CURVE'):continue
    ev=o.evaluated_get(dg);m=ev.to_mesh();points.extend(ev.matrix_world@v.co for v in m.vertices);ev.to_mesh_clear()
lo=Vector(tuple(min(v[i] for v in points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in points) for i in range(3)));center=(hi+lo)/2;d=hi-lo;extent=max(d)
assert extent<.3
cam=sc.camera
for suffix,direction in [('front3q',Vector((2.4,-4,2.5))),('reverse3q',Vector((-3.3,4,2.4)))]:
    cam.location=center+direction.normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=extent*1.26+min(d)*.48
    sc.render.filepath=str(P/'renders'/('P018_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
for o in col.objects:
    if o.type not in ('MESH','CURVE'):continue
    ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles()
    rows.append(dict(vertices=[list((ev.matrix_world@v.co-center)/extent) for v in m.vertices],indices=[list(t.vertices) for t in m.loop_triangles],colors=[list(a.diffuse_color[:3]) if a else [.5,.47,.42] for a in m.materials] or [[.5,.47,.42]],face_material=[t.material_index for t in m.loop_triangles]));ev.to_mesh_clear()
(P/'renders/P018.mesh.json').write_text(json.dumps(rows,separators=(',',':')))
p=json.loads((P/'corrections.json').read_text());p['P018']['dimensions_m']=[round(v,5) for v in d];(P/'corrections.json').write_text(json.dumps(p,indent=2))
cam.location=center+Vector((2.4,-4,2.5)).normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('P001'));bpy.ops.wm.save_as_mainfile(filepath=str(P/'ARKIES_Props_Independent_Scenes.blend'),compress=True)
