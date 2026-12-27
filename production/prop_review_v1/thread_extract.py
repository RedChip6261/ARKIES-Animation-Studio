import bpy,json,math,hashlib
from mathutils import Vector,Matrix
from pathlib import Path
P=Path.cwd(); src=Path('/workspace/shared/prop_review/E002_Thread_Prop_Continuity_Candidate.blend')
bpy.ops.wm.open_mainfile(filepath=str(src));sc=bpy.context.scene;sc.frame_set(25)
o=bpy.data.objects["E002 / 008 • animated geometry"]
dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();a=m.color_attributes["Cloth and skin"]
# Verified connected components, contiguous vertex IDs: two fine loops 130+130, knot 182, two free lengths 56+56.
# Lower arm guard/bands (IDs >=27229) are expressly excluded. No new thread geometry is invented.
ids=list(range(26675,27229));ix={v:i for i,v in enumerate(ids)}
verts=[ev.matrix_world@m.vertices[i].co for i in ids]
faces=[tuple(ix[i] for i in p.vertices) for p in m.polygons if all(i in ix for i in p.vertices)]
colors=[tuple(a.data[i].color) for i in ids]
assert len(verts)==554 and len(faces)>500 and all(max(c[:3])<.011 for c in colors)
rig=bpy.data.objects["Krishna actual source native rig"];wrist=rig.matrix_world@rig.pose.bones["FarHand"].head
axis=(rig.matrix_world@rig.pose.bones["FarForearm"].head-wrist).normalized()
q=axis.rotation_difference(Vector((0,0,1)))
# Rotate rigidly only into wrist-axis-aligned view; exact evaluated face/vertex connectivity preserved.
vs=[q@(v-wrist) for v in verts]
lo=Vector(tuple(min(v[i] for v in vs) for i in range(3)));hi=Vector(tuple(max(v[i] for v in vs) for i in range(3)));center=(hi+lo)*.5
vs=[v-center for v in vs];extent=max(hi-lo)
me=bpy.data.meshes.new('Exact evaluated black wrist thread only');me.from_pydata(vs,[],faces);me.update()
ca=me.color_attributes.new(name='Cloth and skin',type='FLOAT_COLOR',domain='POINT')
for i,c in enumerate(colors):ca.data[i].color=c
me.color_attributes.active_color=ca
mat=o.data.materials[0];me.materials.append(mat)
for face in me.polygons: face.use_smooth=True
col=bpy.data.collections.new('PROP_P015');obj=bpy.data.objects.new('Exact right wrist thread, knot and tails',me);col.objects.link(obj)
bpy.data.libraries.write(str(P/'native/P015.blend'),{col},fake_user=True,compress=True)
e=dict(id='P015',label='Right wrist black thread',kind='NATIVE SOURCE SNAPSHOT (NOT APPROVAL)',source=src.name,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),source_frame=25,source_objects=[o.name+' evaluated vertex IDs 26675–27228'],dimensions_m=[round(v,5) for v in hi-lo],match=['black thread','wrist thread','black knot','thread tighten','thread breaks','thread smoke','knot'],mesh_vertices=554,mesh_faces=len(faces),objects=1,notes='Five complete contiguous dark mesh components from existing animated Krishna source: two closed loops, knot and two tails. Arm guard and rigid bands excluded. Rigid alignment for review only, original scale preserved.')
scripts=[]
for p in sorted(Path('/workspace/scratch/06e52428a14f/places_recovery/canonical_repo/story/original').glob('episode_*.json')):
 j=json.loads(p.read_text())['episode']
 for s in j['scenes']:
  for b in s['shots']:
   if any(k in b['action'].lower() for k in e['match']):scripts.append(dict(beat_id=b['id'],action=b['action']))
e['occurrence_count']=len(scripts);e['occurrences']=scripts
# fresh scene, exact isolated source
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
with bpy.data.libraries.load(str(P/'native/P015.blend'),link=False) as (s,d):d.collections=['PROP_P015']
col=d.collections[0];sc.collection.children.link(col);obj=col.objects[0]
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=sc.render.resolution_y=360;sc.render.resolution_percentage=100;sc.render.threads_mode='FIXED';sc.render.threads=1
sc.world=bpy.data.worlds.new('Neutral studio');sc.world.color=(.19,.22,.25)
sd=sc.display.shading;sd.light='STUDIO';sd.color_type='VERTEX';sd.show_shadows=True;sd.show_cavity=True;sd.cavity_type='BOTH';sd.background_type='WORLD';sc.view_settings.view_transform='Standard'
e['preview_files']=[]
for suffix,direction in [('front3q',Vector((1,-2,3))),('reverse3q',Vector((-2,1,-2)))]:
    cam.location=direction.normalized()*extent*4;cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=extent*1.38
    filename='P015_'+suffix+'.png';sc.render.filepath=str(P/'renders'/filename);bpy.ops.render.render(write_still=True);e['preview_files'].append(filename)
me=obj.data;me.calc_loop_triangles()
rows=[dict(vertices=[list(v.co/extent) for v in me.vertices],indices=[list(t.vertices) for t in me.loop_triangles],colors=[[.8,.8,.8]],face_material=[0]*len(me.loop_triangles),vertex_colors=[list(c[:3]) for c in colors])]
(P/'renders/P015.mesh.json').write_text(json.dumps(rows,separators=(',',':')))
(P/'thread_entry.json').write_text(json.dumps(e,indent=2))
print("EXACT THREAD",len(verts),len(faces),[round(v,5) for v in hi-lo])
