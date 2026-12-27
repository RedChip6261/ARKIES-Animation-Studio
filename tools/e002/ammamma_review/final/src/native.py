"""Build the editable file in Blender 4.3. The existing E002 .blend is never saved."""
import bpy,numpy as np,json,math
from pathlib import Path
from mathutils import Matrix,Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.name='ARKIES • Lakshmi | Character review'
sc.frame_start=1;sc.frame_end=348;sc.render.fps=24
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.resolution_percentage=100
sc.render.engine='CYCLES';sc.cycles.samples=2;sc.cycles.max_bounces=1;sc.cycles.use_denoising=False
sc.view_settings.view_transform='Standard';sc.render.film_transparent=False
def load(p):return json.loads(Path('work/'+p+'.json').read_text())
meta=load('parts');seq=load('acting');rig=meta['rig']
data=np.load('work/actor.npz',allow_pickle=False)
pts=data['xyz'];tri=data['tri'];clr=data['tint'].clip(0,1);delta=data['shapes']
def link(name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
skin=link('01 | Lakshmi');head=link('02 | Face • six controls');cloth=link('03 | Handloom');locks=link('04 | Silver hair and gold');stage=link('05 | Studio')
A=bpy.data.armatures.new('Ammamma • skeleton');R=bpy.data.objects.new('Lakshmi • 51 controls',A);skin.objects.link(R)
R.show_in_front=False;A.display_type='OCTAHEDRAL';bpy.context.view_layer.objects.active=R;R.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(p,q,parent,z) in rig.items():
 b=A.edit_bones.new(name);b.head=p;b.tail=q;b.align_roll(Vector(z))
 if parent:b.parent=A.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
for k in meta['keys']:
 R[k]=0.;R.id_properties_ui(k).update(min=-1 if k.startswith('Look')else 0,max=1,default=0.)
for i,k in enumerate(meta['keys']):
 for f,q in enumerate(seq,1):
  R[k]=q['controls'][i];R.keyframe_insert(data_path='["'+k+'"]',frame=f,group='Facial controls')
def shader(name,style):
 m=bpy.data.materials.new('Lakshmi • '+name);m.use_nodes=True;N=m.node_tree.nodes;N.clear();L=m.node_tree.links
 def node(k,x,y):
  q=N.new(k);q.location=x,y;return q
 col=node('ShaderNodeVertexColor',-900,300);col.layer_name='Pigment'
 normal=node('ShaderNodeNewGeometry',-900,0)
 dot=node('ShaderNodeVectorMath',-680,0);dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.44,-.74,.52);L.new(normal.outputs['Normal'],dot.inputs[0])
 ramp=node('ShaderNodeValToRGB',-460,-4);L.new(dot.outputs['Value'],ramp.inputs[0])
 r=ramp.color_ramp;r.interpolation='EASE';r.elements[0].color=(.51,.34,.44,1) if style==1 else (.34,.31,.46,1)
 r.elements[1].color=(1.08,1.03,.96,1);r.elements.new(.22).color=(.84,.71,.72,1)
 mult=node('ShaderNodeMixRGB',-120,280);mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
 L.new(col.outputs[0],mult.inputs[1]);L.new(ramp.outputs[0],mult.inputs[2])
 em=node('ShaderNodeEmission',130,300);L.new(col.outputs[0] if style==3 else mult.outputs[0],em.inputs[0]);em.inputs[1].default_value=1.12 if style==2 else 1
 out=node('ShaderNodeOutputMaterial',360,300);L.new(em.outputs[0],out.inputs[0])
 return m
mats=[shader(s,i)for i,s in enumerate(('Cotton','Skin','Brass','Kohl','Silver'))]
lin=np.where(clr<=.04045,clr/12.92,((clr+.055)/1.055)**2.4)
for name,a,n,offset,ntri,bind in meta['sections']:
 mesh=bpy.data.meshes.new(name);o=bpy.data.objects.new(name,mesh)
 coll=cloth if name.startswith(('02','03')) else skin if name.startswith('01') else head if 10<=int(name[:2])<=15 else locks
 coll.objects.link(o)
 o.parent=R
 mesh.vertices.add(n);mesh.vertices.foreach_set('co',pts[a:a+n].ravel())
 faces=tri[offset:offset+ntri]
 mesh.loops.add(3*ntri);mesh.loops.foreach_set('vertex_index',np.ascontiguousarray(faces[:,:3]-a).ravel())
 mesh.polygons.add(ntri);mesh.polygons.foreach_set('loop_start',np.arange(ntri,dtype='i')*3)
 mesh.update(calc_edges=True)
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',faces[:,3].copy())
 mesh.polygons.foreach_set('use_smooth',np.ones(ntri,dtype=bool))
 colors=mesh.color_attributes.new('Pigment','FLOAT_COLOR','POINT')
 colors.data.foreach_set('color',np.column_stack([lin[a:a+n],np.ones(n,dtype='f')]).astype('f').ravel())
 o.color=tuple(lin[a:a+n].mean(0))+(1.,)
 if name in meta['weightnames']:
  w=data['weights'+str(meta['weightnames'].index(name))]
  groups=[o.vertex_groups.new(name=k)for k in list(rig)[:w.shape[1]]]
  for j,g in enumerate(groups):
   for i in np.flatnonzero(w[:,j]>1.e-6):g.add([int(i)],float(w[i,j]),'REPLACE')
 else:o.vertex_groups.new(name=bind).add(list(range(n)),1.,'REPLACE')
 if coll==head:
  o.shape_key_add(name='Basis',from_mix=False)
  for j,k in enumerate(meta['keys']):
   d=delta[j,a-meta['face'][0]:a-meta['face'][0]+n]
   if abs(d).max()<1e-8:continue
   q=o.shape_key_add(name=k,from_mix=False);q.data.foreach_set('co',(pts[a:a+n]+d).ravel())
   if k.startswith('Look'):q.slider_min=-1
   driver=q.driver_add('value').driver;driver.type='AVERAGE'
   var=driver.variables.new();var.name='influence';var.type='SINGLE_PROP';tar=var.targets[0];tar.id=R;tar.data_path='["'+k+'"]'
 ar=o.modifiers.new('Anatomy','ARMATURE');ar.object=R
 o['source_range']=str([a,a+n])
for f,q in enumerate(seq,1):
 for name,rot in q['rots'].items():
  b=R.pose.bones[name];b.rotation_mode='QUATERNION';rest=b.bone.matrix_local.to_3x3()
  par=Matrix(q['rots'].get(b.parent.name,Matrix.Identity(3)))
  quat=(rest.inverted()@par.inverted()@Matrix(rot)@rest).to_quaternion()
  if b.rotation_quaternion.dot(quat)<0:quat.negate()
  b.rotation_quaternion=quat;b.keyframe_insert(data_path='rotation_quaternion',frame=f,group=name)
cam=bpy.data.cameras.new('Portrait • 36 mm gate');cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.clip_start=.01
o=bpy.data.objects.new('Portrait camera',cam);stage.objects.link(o);sc.camera=o;o.rotation_mode='QUATERNION'
for f,q in enumerate(seq,1):
 c=q['camera'];o.location=c[:3];a=Vector(c[3:6])-o.location;quat=a.to_track_quat('-Z','Y')
 if o.rotation_quaternion.dot(quat)<0:quat.negate()
 o.rotation_quaternion=quat;cam.lens=36*a.length/c[6]
 o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_quaternion',frame=f);cam.keyframe_insert(data_path='lens',frame=f)
for ac in bpy.data.actions:
 for fc in ac.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
for f,k in ((1,'Listen'),(24,'Recognition'),(56,'Reassure'),(85,'Turntable'),(164,'Pallu'),(245,'The gesture'),(302,'Smile')):sc.timeline_markers.new(k,frame=f)
world=bpy.data.worlds.new('Peach studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.96,.694,.492,1);sc.world=world
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='VERTEX';sp.shading.light='STUDIO';sp.overlay.show_overlays=False
  sp.region_3d.view_distance=2.29;sp.region_3d.view_location=(0,0,.803);sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=9
sc['ARKIES']='Original review candidate • use 51 controls > Custom Properties for facial keys. Full motion 1–348. Native shader is a simple proof. C++ final pass adds contours, soft shadows and sunset.'
sc.frame_set(297)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('art/Ammamma.blend').resolve()),compress=True)
