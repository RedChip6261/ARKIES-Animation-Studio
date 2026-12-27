from pathlib import Path
import bpy,math,json
from mathutils import Vector
from math import sin,cos
P=Path.cwd()
bpy.ops.wm.open_mainfile(filepath=str(P/'ARKIES_Props_Review.blend'))
# Visually detected problems on isolated concept renders; fix only draft geometry.
ring=bpy.data.collections['PROP_P018']
for o in ring.objects:
    if o.name.startswith('engraved bead'):
        o.location.x*=0.76
        o.location.y=.055+(o.location.y-.055)*.76
        o.location.z=.030
        o.scale*=.92
# Attach gem to ring with supporting gold bezel, still a concept.
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=(0,.052,.018))
bz=bpy.context.object;bz.name='Royal signet attached gold bezel';bz.scale=(.026,.023,.009)
for c in list(bz.users_collection):c.objects.unlink(bz)
ring.objects.link(bz);bz.data.materials.append(bpy.data.materials['Antique gold'])
for p in bz.data.polygons:p.use_smooth=True
target=bpy.data.collections['PROP_P031']
# Nested concentric target disks slightly separate by radius to remain visible from front.
rings=sorted([o for o in target.objects if o.name.startswith('painted circular ring')],key=lambda o:o.dimensions.x,reverse=True)
for i,o in enumerate(rings):o.location.y=-.100-i*.007
# Asymmetric natural fold, rather than the earlier machine-regular rippling
def height(x,y):
    return .053+(.035+.019*cos(y*4.2))*sin(x*19.5+2.2*y+1.2*sin(y*5))+.014*cos(y*13.5+1.7*x)+.012*cos(x*34-y*3)
for aid in ['P025','P026']:
    co=bpy.data.collections['PROP_'+aid]
    for o in co.objects:
        if o.type=='MESH' and ('blanket' in o.name.lower() or 'sling' in o.name.lower()):
            for v in o.data.vertices:v.co.z=height(v.co.x,v.co.y)
        elif o.type=='CURVE' and (o.name.startswith('woven selvedge') or o.name.startswith('visible white stitch')):
            for sp in o.data.splines:
                for pt in sp.points:pt.co.z=height(pt.co.x,pt.co.y)+(0.005 if 'stitch' in o.name else 0)
# Preserve native thread group by appending exact isolated extraction.
with bpy.data.libraries.load(str(P/'native/P015.blend'),link=False) as (s,d):d.collections=['PROP_P015']
thread=d.collections[0]
base=bpy.context.scene
for co in bpy.data.collections:
    if co.name.startswith('PROP_'):co.hide_render=False;co.hide_viewport=False
PROPS=sorted([co for co in bpy.data.collections if co.name.startswith('PROP_')],key=lambda c:c.name)
# New independent asset scenes. No overlapping stage, native dimensions retained.
scenes=[]
neutral=bpy.data.worlds.new('Catalog neutral environment');neutral.color=(.12,.145,.18)
for co in PROPS:
    aid=co.name.split('_',1)[1];sc=bpy.data.scenes.new(aid+" · "+co.name)
    sc.collection.children.link(co)
    cam=bpy.data.objects.new(aid+' review camera',bpy.data.cameras.new(aid+' review camera'));sc.collection.objects.link(cam);sc.camera=cam
    pts=[o.matrix_world@Vector(p) for o in co.objects if o.type in ('MESH','CURVE') for p in o.bound_box]
    lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)));center=(hi+lo)/2;d=hi-lo;extent=max(d)
    sc.world=neutral;sc.render.engine='BLENDER_WORKBENCH';sc.render.threads_mode='FIXED';sc.render.threads=1
    sc.render.resolution_x=sc.render.resolution_y=360;sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sd=sc.display.shading;sd.light='STUDIO';sd.color_type='VERTEX' if aid=='P015' else 'TEXTURE' if aid=='P010' else 'MATERIAL';sd.show_shadows=True;sd.show_cavity=True;sd.cavity_type='BOTH';sd.background_type='WORLD'
    camera_dir=Vector((2.4,-4,2.5))
    if aid=='P010':
        obj=next(o for o in co.objects if o.name.startswith("Exact inherited"));camera_dir=obj.data.polygons[0].normal+Vector((-.08,.22,.18))
        for m in obj.data.materials:
            if m and m.use_nodes:
                nodes=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
                if nodes:m.node_tree.nodes.active=nodes[0]
    if aid=='P015':camera_dir=Vector((1,-2,3))
    cam.location=center+camera_dir.normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=extent*1.26+min(d)*.48 if aid not in ['P010','P015'] else extent*1.47
    scenes.append((aid,sc,co,center,d,extent))
bpy.context.window.scene=scenes[0][1]
bpy.data.scenes.remove(base)
# Final source pack separate: 67 independent named scenes.
bpy.ops.wm.save_as_mainfile(filepath=str(P/'ARKIES_Props_Independent_Scenes.blend'),compress=True)
# Rerender the four corrected draft props from the new source.
patch={}
for aid,sc,co,center,d,extent in scenes:
    if aid not in ['P018','P025','P026','P031']:continue
    bpy.context.window.scene=sc;bpy.context.view_layer.update()
    cam=sc.camera
    for suffix,direction in [('front3q',Vector((2.4,-4,2.5))),('reverse3q',Vector((-3.3,4,2.4)))]:
        cam.location=center+direction.normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=extent*1.26+min(d)*.48
        sc.render.filepath=str(P/'renders'/(aid+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
    dg=bpy.context.evaluated_depsgraph_get();rows=[]
    for o in co.objects:
        if o.type not in ('MESH','CURVE'):continue
        ev=o.evaluated_get(dg);me=ev.to_mesh()
        if not me:continue
        me.calc_loop_triangles()
        rows.append(dict(vertices=[list((ev.matrix_world@v.co-center)/extent) for v in me.vertices],indices=[list(t.vertices) for t in me.loop_triangles],colors=[list(m.diffuse_color[:3]) if m else [.5,.47,.42] for m in me.materials] or [[.5,.47,.42]],face_material=[t.material_index for t in me.loop_triangles]))
        ev.to_mesh_clear()
    (P/'renders'/(aid+'.mesh.json')).write_text(json.dumps(rows,separators=(',',':')))
    patch[aid]={"objects":len(co.objects),"dimensions_m":[round(v,5) for v in d],"visual_correction":"Gold bezel/beads connected" if aid=='P018' else "Nested target color rings separated" if aid=='P031' else "Asymmetric cloth fold and continuous border"}
(P/'corrections.json').write_text(json.dumps(patch,indent=2))
print('INDEPENDENT SCENES',len(scenes),flush=True)
