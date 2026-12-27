import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path.cwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(P/"native/P010.blend"),link=False) as (a,b):b.collections=a.collections
col=b.collections[0];sc.collection.children.link(col)
obj=next(o for o in col.objects if o.name.startswith("Exact inherited"))
mat=obj.data.materials[0];node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');mat.node_tree.nodes.active=node
img=node.image;img.save_render(str(P/"renders/P010_painting.png"),scene=sc)
cam=bpy.data.objects.new('Portrait review camera',bpy.data.cameras.new('Portrait review camera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
pts=[o.matrix_world@Vector(p) for o in col.objects for p in o.bound_box]
lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)));center=(lo+hi)/2;size=max(hi-lo)
normal=obj.data.polygons[0].normal.copy()
sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=sc.render.resolution_y=360;sc.render.resolution_percentage=100;sc.render.threads_mode='FIXED';sc.render.threads=1
sc.world=bpy.data.worlds.new('Neutral studio');sc.world.color=(.12,.145,.18)
sd=sc.display.shading;sd.light='STUDIO';sd.color_type='TEXTURE';sd.show_shadows=True;sd.show_cavity=True;sd.cavity_type='BOTH';sd.background_type='WORLD';sc.view_settings.view_transform='Standard'
for suffix,dir in [('front3q',normal+Vector((-.08,.22,.18))),('reverse3q',-normal+Vector((.12,-.19,.27)))]:
    cam.location=center+dir.normalized()*size*3
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=size*1.47
    sc.render.filepath=str(P/'renders'/('P010_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
# Preserve exact painted plane UVs in live viewer. Duplicate corners per triangle to avoid UV seam problems.
rows=[]
dg=bpy.context.evaluated_depsgraph_get()
for o in col.objects:
    ev=o.evaluated_get(dg);me=ev.to_mesh()
    if not me:continue
    me.calc_loop_triangles();verts=[];indices=[];uv=[];face_material=[]
    for t in me.loop_triangles:
        i=len(verts);indices.append([i,i+1,i+2]);face_material.append(t.material_index)
        for loop_index in t.loops:
            v=me.vertices[me.loops[loop_index].vertex_index];verts.append(list((ev.matrix_world@v.co-center)/size))
            if me.uv_layers.active:uv.append(list(me.uv_layers.active.data[loop_index].uv))
    row=dict(vertices=verts,indices=indices,colors=[list(m.diffuse_color[:3]) if m else [.5,.47,.42] for m in me.materials] or [[.5,.47,.42]],face_material=face_material)
    if o==obj and uv:row['uv']=uv;row['texture']='P010_painting.png'
    rows.append(row);ev.to_mesh_clear()
(P/'renders/P010.mesh.json').write_text(json.dumps(rows,separators=(',',':')))
