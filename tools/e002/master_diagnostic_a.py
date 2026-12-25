"""Actual independent elderly body/rig turnaround and expression diagnostic.
Load the staged native Blender scene produced by the real E002 entrypoint.
Baseline camera positions saved once, reused unchanged for repaired version.
No synthetic frames or replacement body. The isolated neutral rig pose remains
an actual evaluated pose, not a flattened model picture."""
import bpy,sys,math,json,pathlib
from mathutils import Vector,Matrix
args=sys.argv[sys.argv.index('--')+1:]
out=pathlib.Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
ref=pathlib.Path(args[1]).resolve();before='--before' in args;samples_only='--samples-only' in args
scene=bpy.context.scene
col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
rig=next(o for o in col.objects if o.type=='ARMATURE')
body=next(o for o in col.objects if o.name.startswith('Lakshmi unique'))
scene.frame_set(1);bpy.context.view_layer.update()
poses={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
rig.animation_data_clear()
for b in rig.pose.bones:b.matrix_basis=poses[b.name]
keys=body.data.shape_keys
if keys:
 keys.animation_data_clear()
 for k in keys.key_blocks:
  if k.name!='Basis':k.value=0.
keep={o.name for o in col.objects}
for o in scene.objects:
 if o==rig or o.parent==rig or any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers):keep.add(o.name)
for o in scene.objects:
 if o.type not in ('CAMERA','LIGHT') and o.name not in keep:
  o.animation_data_clear();o.hide_render=True
 if o.name.startswith('Lakshmi final cheek tearline'):o.animation_data_clear();o.hide_render=True
 if o.name in keep and o.type=='CURVE':
  o.animation_data_clear()
  if getattr(o.data,'shape_keys',None):
   o.data.shape_keys.animation_data_clear()
   for k in o.data.shape_keys.key_blocks:
    if k.name!='Basis':k.value=0
# True evaluated world-space body bounds, excluding hidden legacy proxy.
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);mesh=ev.to_mesh()
verts=[ev.matrix_world@v.co for v in mesh.vertices];ev.to_mesh_clear()
lo=Vector(tuple(min(v[a] for v in verts) for a in range(3)));hi=Vector(tuple(max(v[a] for v in verts) for a in range(3)))
center=(lo+hi)/2;head=rig.matrix_world@rig.pose.bones['head'].head
# Stable forward axis from actual source pose (head bone rest/world).
# Baseline camera geometry is computed once; repaired frames reuse it exactly.
if before:
 forward=rig.pose.bones['head'].matrix.to_3x3()@Vector((0,0,-1));forward.z=0
 if forward.length<.1:forward=Vector((0,-1,0))
 forward.normalize()
 # Front eye direction: body root was authored with negative Y front.
 if forward.y>0:forward=-forward
 camera_refs={'full_target':list(center),'face_target':list(head+Vector((0,0,.095))),
              'forward':list(forward),'full_distance':max(3.4,(hi.z-lo.z)*2.45),'face_distance':.86}
 ref.parent.mkdir(parents=True,exist_ok=True);ref.write_text(json.dumps(camera_refs,indent=2))
else:camera_refs=json.loads(ref.read_text())
full=Vector(camera_refs['full_target']);face=Vector(camera_refs['face_target']);forward=Vector(camera_refs['forward'])
cam=scene.camera;cam.animation_data_clear();cam.data.animation_data_clear()
cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.37,.43,.53,1);bg.inputs[1].default_value=.35
for o in list(scene.objects):
 if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
def area(name,loc,target,power,color,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
area('Diagnostic soft key',full+Vector((-2.4,-3.2,3.0)),full,470,(1,.86,.72),2.8)
area('Diagnostic cool fill',full+Vector((2.8,-2.0,1.7)),full,220,(.78,.88,1),3)
area('Diagnostic neutral rim',full+Vector((.1,2.5,2.1)),full,160,(1,.90,.77),2)
# Actual studio floor does not conceal feet; floor sits just below observed lowest vertex.
bpy.ops.mesh.primitive_plane_add(size=10,location=(full.x,full.y,lo.z-.008));floor=bpy.context.object;floor.name='Diagnostic physical ground'
m=bpy.data.materials.new('Neutral QA floor');m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.26,.29,.34,1);floor.data.materials.append(m)
scene.render.fps=24;scene.frame_start=1;scene.frame_end=192
def camera_frame(f):
 if f<=96:
  angle=2*math.pi*(f-1)/96;c=math.cos(angle);s=math.sin(angle)
  ray=Vector((forward.x*c-forward.y*s,forward.x*s+forward.y*c,.04)).normalized()
  target=full;dist=camera_refs['full_distance'];fov=37
 else:
  ray=Vector((forward.x,forward.y,.015)).normalized();target=face;dist=camera_refs['face_distance'];fov=35
 cam.location=target+ray*dist;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
 cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(fov/2)))
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
for f in range(1,193):camera_frame(f)
# Actual existing shape keys, not GUI screenshots or generated faces.
if keys:
 expression_keys={'concern':'Worried quiet expression','warning':'Protective warning expression','warmth':'Warm reassurance expression','jaw':'Measured jaw opening','round':'Rounded vowel mouth','wide':'Wide vowel mouth','close':'Bilabial lip closure','blink':'Natural eyelid blink'}
 sequences=[(1,{}),(96,{}),(97,{}),(109,{}),(120,{'concern':1}),(132,{'warning':1}),(145,{'warmth':1}),(158,{'jaw':.70,'round':.80}),(171,{'jaw':.52,'wide':.76}),(178,{'close':1}),(184,{'blink':1}),(189,{}),(192,{})]
 if before:sequences=[(1,{}),(192,{})]
 for f,vals in sequences:
  for slug,name in expression_keys.items():
   k=keys.key_blocks.get(name)
   if k:k.value=vals.get(slug,0);k.keyframe_insert('value',frame=f)
# Log real rig/mesh evidence; artists still must inspect every view.
report={'rig_bones':len(rig.pose.bones),'body_vertices':len(body.data.vertices),'body_polygons':len(body.data.polygons),'camera_reference':str(ref),'visible_objects':len(keep),'stage':'before' if before else 'candidate','artistic_pass':False}
(out/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
if before or samples_only:
 for f in ((1,25,49,73,97) if before else (1,25,49,73,97,120,132,145,158,171,178,184)):
  scene.frame_set(f);scene.render.filepath=str(out/f'view_{f:03}.png');bpy.ops.render.render(write_still=True)
else:
 scene.frame_set(1);scene.render.filepath=str(out/'frame_');bpy.ops.wm.save_as_mainfile(filepath=str(out/'diagnostic_A.blend'),compress=True);bpy.ops.render.render(animation=True)
