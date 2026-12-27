from pathlib import Path
import bpy,json,math,time
from mathutils import Vector
P=Path('/workspace/scratch/06e52428a14f/prop_review/cinematic_v2/all');G=P/'ARKIES_Prop_Geometry_Rev2.blend'
for t in range(300):
    if G.exists() and G.stat().st_size>0:break
    time.sleep(2)
bpy.ops.wm.open_mainfile(filepath=str(G))
(P/'neutral').mkdir(exist_ok=True)
entries=json.loads((P.parent.parent/'inventory.json').read_text())
ids=[e['id'] for e in entries]
for id in ids:
    sc=next(s for s in bpy.data.scenes if s.name.startswith(id+' ·'));bpy.context.window.scene=sc
    col=bpy.data.collections['PROP_'+id];bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    pts=[]
    for o in col.objects:
        ev=o.evaluated_get(dg)
        if o.type not in ('MESH','CURVE'):continue
        m=ev.to_mesh()
        if m:pts.extend(ev.matrix_world@v.co for v in m.vertices)
        ev.to_mesh_clear()
    lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)));d=hi-lo;center=(lo+hi)/2;extent=max(d)
    if id=='P010':
        obj=next(o for o in col.objects if o.name.startswith('Exact inherited'));direc=obj.data.polygons[0].normal+Vector((-.08,.22,.18))
    elif id=='P015':direc=Vector((1,-2,3))
    else:direc=Vector((2.4,-4,2.5))
    cam=sc.camera;cam.location=center+direc.normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=extent*1.38+min(d)*.52
    sc.render.engine='BLENDER_WORKBENCH';sc.render.use_freestyle=False;sc.render.resolution_x=sc.render.resolution_y=320;sc.render.resolution_percentage=100;sc.render.threads_mode='FIXED';sc.render.threads=1
    sc.render.image_settings.file_format='PNG';sd=sc.display.shading;sd.light='STUDIO';sd.color_type='SINGLE';sd.single_color=(.63,.61,.58);sd.show_shadows=True;sd.show_cavity=True;sd.cavity_type='WORLD';sd.background_type='WORLD'
    if not sc.world:sc.world=bpy.data.worlds.new('Neutral shape')
    sc.world.color=(.12,.145,.18);sc.view_settings.view_transform='Standard'
    dest=P/'neutral'/(id+'_neutral_front.png');sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
    print('NEUTRAL',id,flush=True)
