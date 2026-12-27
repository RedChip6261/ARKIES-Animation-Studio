import bpy,sys,json,shutil
from pathlib import Path
from mathutils import Vector
P=Path('/workspace/scratch/06e52428a14f/prop_review/cinematic_v2');OUT=P/'all';F=OUT/'ARKIES_Props_Cinematic_67.blend'
sys.path.insert(0,str(P));import prop_lookdev as L
from shadow_studio import attach_shadow
L.OUT=OUT
bpy.ops.wm.open_mainfile(filepath=str(F))
id='P053';sc=next(s for s in bpy.data.scenes if s.name.startswith(id+' ·'));bpy.context.window.scene=sc;co=bpy.data.collections['PROP_'+id]
# Neutral gray proof showed seed pod center unsupported. Add small organic receptacle inside original petals, not above the silhouette.
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=(0,0,.033));o=bpy.context.object;o.name='Continuous organic lotus receptacle';o.scale=(.042,.042,.024)
for cc in list(o.users_collection):cc.objects.unlink(o)
co.objects.link(o);o.data.materials.append(bpy.data.materials.get('ARKIES Stylized V2 | Wild leaf') or L.make_mat(bpy.data.materials['Wild leaf']))
for face in o.data.polygons:face.use_smooth=True
bpy.context.view_layer.update();lo,hi=L.extent_col(co,sc);d=hi-lo;center=(lo+hi)*.5;extent=max(d)
attach_shadow(sc,co,id,OUT,center,extent,lo)
for suffix,rev in [('warm_front3q',False),('warm_reverse3q',True)]:
    L.cam_view(sc,co,id,center,d,extent,rev);sc.render.filepath=str(OUT/'renders'/(id+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
floor=next(o for o in sc.objects if o.name.startswith('LOOKDEV ground'));floor.hide_render=True
sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=sc.render.resolution_y=320;sc.render.use_freestyle=False;sd=sc.display.shading;sd.light='STUDIO';sd.color_type='SINGLE';sd.single_color=(.63,.61,.58);sd.show_cavity=True;sd.cavity_type='WORLD';sd.background_type='WORLD';sc.world.color=(.12,.145,.18);L.cam_view(sc,co,id,center,d,extent,False)
sc.render.filepath=str(OUT/'neutral'/(id+'_neutral_front.png'));bpy.ops.render.render(write_still=True)
floor.hide_render=False;sc.render.engine='CYCLES';sc.render.resolution_x=sc.render.resolution_y=400;sc.render.use_freestyle=True
L.cam_view(sc,co,id,center,d,extent,False)
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('P001 ·'));bpy.ops.wm.save_as_mainfile(filepath=str(F),compress=True)
p=OUT/'geometry_revision.json';a=json.loads(p.read_text())
for e in a:
    if e['id']==id:e['geometry_changes'].append('Neutral proof showed suspended flower center; added actual continuous green receptacle connecting petal bases and seed pod inside prior silhouette.');e['candidate_dimensions_m']=list(d);e['object_count']=len(co.objects)
p.write_text(json.dumps(a,indent=2))
print('LOTUS RECEPTACLE REPAIRED',flush=True)
