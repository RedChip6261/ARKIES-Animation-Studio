"""Build a fresh scene from the solo cache or pass -- SHOT_FOLDER for an ensemble."""
from pathlib import Path
import bpy, json, math, os, struct, sys, numpy as np
from mathutils import Vector, Quaternion
if not bpy.app.background:
 raise RuntimeError('Build caches using a background Blender process with --factory-startup.')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)>1: raise ValueError('Pass one shot directory after --')
D=Path(args[0] if args else 'blender').resolve()
meta=json.loads((D/'description.json').read_text())
N=meta['vertexCount']
shot=meta.get('format')=='arkies-shot/1'
stem='Shot' if shot else 'Krishna'
cache=D/(stem+'.pc2')
target=D/(stem+'.blend')
label=(meta['episode']+' / '+str(meta['cut']).zfill(3)) if shot else stem
if args and not shot: raise ValueError('Expected an ARKIES shot directory')
if shot and (target.exists() or target.is_symlink()):
 raise FileExistsError('Keep existing edits and create a fresh scene in another directory')
with cache.open('rb') as stream:
 header=struct.unpack('<12siiffi',stream.read(32))
if header!=(b'POINTCACHE2\0',1,N,0.,1.,meta['count']) or cache.stat().st_size!=32+12*N*meta['count']:
 raise ValueError('Incomplete cache or invalid PC2 header')
# A clean scene in THIS factory process only; do not run this on an unsaved file.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.resolution_x=1080
scene.render.resolution_y=1920
scene.render.resolution_percentage=100
scene.render.fps=meta['fps'];scene.frame_start=1;scene.frame_end=meta['count']
if shot:
 scene.name=label
 scene['ARKIES_start_frame48']=meta['frame48'][0]
 scene['ARKIES_end_frame48_exclusive']=meta['frame48'][1]
 scene.timeline_markers.new(meta['label'],frame=1)
scene.world=bpy.data.worlds.new("Palette")
scene.world.color=(.12,.09,.17)
scene.view_settings.view_transform='Standard'
vertices=np.fromfile(cache,'<f4',offset=32,count=3*N).reshape((-1,3))
faces=np.fromfile(D/'triangles.u32','<u4').reshape((-1,3))
if not np.isfinite(vertices).all() or faces.max()>=N: raise ValueError('Invalid mesh data')
mesh=bpy.data.meshes.new(label+' / indexed surfaces')
mesh.from_pydata(vertices.tolist(),[],faces.tolist());mesh.update()
hero=bpy.data.objects.new(label+' • animated geometry',mesh);scene.collection.objects.link(hero)
mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=np.bool_))
tint=mesh.color_attributes.new(name='Cloth and skin',type='FLOAT_COLOR',domain='POINT')
rgb=np.ones((N,4),dtype=np.float32)
rgb[:,:3]=np.fromfile(D/'tint.f32','<f4').reshape((-1,3))
tint.data.foreach_set('color',rgb.ravel())
for part in meta['slices']:
 i=int(part['start'])
 group=hero.vertex_groups.new(name=part['name'])
 group.add(list(range(i,i+int(part['count']))),1,'REPLACE')
mat=bpy.data.materials.new('Vertex palette • relightable');mat.use_nodes=True
nt=mat.node_tree
paint=nt.nodes.new('ShaderNodeVertexColor')
paint.layer_name=tint.name
bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.78
paint.location=(-430,225);nt.links.new(paint.outputs['Color'],bs.inputs['Base Color']);mesh.materials.append(mat)
anim=hero.modifiers.new('Three.js shapes • 48 fps','MESH_CACHE')
anim.cache_format='PC2';anim.filepath=str(cache)
anim.forward_axis='POS_Y';anim.up_axis='POS_Z';anim.frame_start=1.0
anim.time_mode='FRAME';anim.interpolation='LINEAR'
camd=bpy.data.cameras.new('Vertical lens');cam=bpy.data.objects.new('Director',camd);scene.collection.objects.link(cam)
scene.camera=cam;camd.sensor_fit='VERTICAL'
camd.lens=camd.sensor_height/(2*math.tan(math.radians(33/2)))
camd.clip_start=meta.get('cameraNear',.072);camd.clip_end=meta.get('cameraFar',60)
cam.rotation_mode='QUATERNION';last=None
cameras=json.loads((D/'camera.json').read_text())
if len(cameras)!=meta['count']:raise ValueError('Camera sample count differs from PC2')
for f,x,y,z,i,j,k,w,*lens in cameras:
 if shot:
  camd.lens=camd.sensor_height/(2*math.tan(math.radians(lens[0]/2)))
  camd.keyframe_insert(data_path='lens',frame=f)
 q=Quaternion((w,i,j,k))
 if last is not None and q.dot(last)<0:q.negate()
 last=q.copy()
 cam.location=(x,y,z);cam.rotation_quaternion=q
 cam.keyframe_insert(data_path='location',frame=f)
 cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
# Optional reference markers. These do not drive the cache; edit performance in JS.
refs=bpy.data.collections.new(str(len(meta["bones"]))+" joint paths • toggle to inspect")
scene.collection.children.link(refs)
motion=np.fromfile(D/'joints.f32','<f4').reshape(meta['count'],len(meta['bones']),3)
for i,name in enumerate(meta['bones']):
 p=bpy.data.objects.new(name,None)
 refs.objects.link(p);p.empty_display_size=.013 if 'Digit' in name else .026;p.empty_display_type='SPHERE';p.show_in_front=True
 for t,sample in enumerate(motion[:,i,:]):
  p.location=sample.tolist();p.keyframe_insert(data_path='location',frame=t+1)
refs.hide_viewport=True;refs.hide_render=True
for xyz,watts,color in [((-3,1,4),600,(1,.89,.77)),((1,-2,3),190,(.65,.73,1)),((2,2,2),260,(1,.56,.3))]:
 data=bpy.data.lights.new('Softbox','AREA');data.energy=watts;data.color=color;data.size=3.5
 obj=bpy.data.objects.new('Softbox',data)
 scene.collection.objects.link(obj);obj.location=xyz
 obj.rotation_euler=(Vector((0,0,1))-obj.location).to_track_quat('-Z','Y').to_euler()
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.shading.type='SOLID';space.shading.color_type='VERTEX'
   space.overlay.show_overlays=False
   space.region_3d.view_perspective='CAMERA'
   space.region_3d.view_camera_zoom=5
def validate():
 peak=0.0
 for row in json.loads((D/'checks.json').read_text()):
  scene.frame_set(row['f']+1)
  evaluated=hero.evaluated_get(bpy.context.evaluated_depsgraph_get())
  for i,x,y,z in row['points']:
   err=(evaluated.data.vertices[i].co-Vector((x,y,z))).length
   peak=max(peak,err)
 print('Cache sample error (m):',peak)
 if peak>1e-5:raise ValueError('Cache did not match exported sample coordinates')
validate()
scene.frame_set(1)
hero.select_set(True);bpy.context.view_layer.objects.active=hero
# Before saving a fresh .blend, Blender resolves relative modifier paths from CWD.
cwd=Path.cwd()
try:
 os.chdir(D)
 anim.filepath='//'+cache.name
 result=bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
 if 'FINISHED' not in result: raise RuntimeError('Blender did not save the project')
finally:
 os.chdir(cwd)
