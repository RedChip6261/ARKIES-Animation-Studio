from pathlib import Path
import bpy,json,math
from mathutils import Vector
P=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(P/'ARKIES_Props_Independent_Scenes.blend'))
sc=next(s for s in bpy.data.scenes if s.name.startswith('P027'));bpy.context.window.scene=sc;co=bpy.data.collections['PROP_P027'];o=next(o for o in co.objects if o.name.startswith('Cotton cloth cover'))
for v in o.data.vertices:
 x,y=v.co.x,v.co.y;r=math.hypot(x,y);v.co.z=.126+.008*math.sin(x*37+y*11)+.006*math.cos(y*26)-max(0,r-.173)*.65
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();points=[];rows=[]
for o in co.objects:
 ev=o.evaluated_get(dg);m=ev.to_mesh();points.extend(ev.matrix_world@v.co for v in m.vertices);ev.to_mesh_clear()
lo=Vector(tuple(min(v[i] for v in points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in points) for i in range(3)));center=(lo+hi)/2;d=hi-lo;extent=max(d);cam=sc.camera
for suffix,direction in [('front3q',Vector((2.4,-4,2.5))),('reverse3q',Vector((-3.3,4,2.4)))]:
 cam.location=center+direction.normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=extent*1.38+min(d)*.35
 sc.render.filepath=str(P/'renders'/('P027_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
for o in co.objects:
 ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();rows.append(dict(vertices=[list((ev.matrix_world@v.co-center)/extent) for v in m.vertices],indices=[list(t.vertices) for t in m.loop_triangles],colors=[list(a.diffuse_color[:3]) if a else [.5,.47,.42] for a in m.materials] or [[.5,.47,.42]],face_material=[t.material_index for t in m.loop_triangles]));ev.to_mesh_clear()
(P/'renders/P027.mesh.json').write_text(json.dumps(rows,separators=(',',':')))
patch=json.loads((P/'inventory.json').read_text())
for e in patch:
 if e['id']=='P027':e['dimensions_m']=[round(v,5) for v in d];e['visual_correction']='Restored continuous raised cotton cover above bowl rim; hangs only outside vessel.'
(P/'inventory.json').write_text(json.dumps(patch,indent=2))
cam.location=center+Vector((2.4,-4,2.5)).normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('P001'));bpy.ops.wm.save_as_mainfile(filepath=str(P/'ARKIES_Props_Independent_Scenes.blend'),compress=True)
