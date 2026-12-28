import bpy as b, math,sys,os,json
from mathutils import Vector
name=sys.argv[-1]
out=os.path.abspath('r2/'+name)
s=b.context.scene
s.frame_set(136);s.render.use_compositing=False;s.render.use_border=False;s.render.image_settings.file_format="PNG"
s.render.use_persistent_data=True
rig=next(o for o in s.objects if o.type=='ARMATURE')
meshes=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
z=max((o.matrix_world@Vector(v)).z for o in meshes for v in o.bound_box)
print('DATA',name,z,rig.pose.bones.keys()[:12],[(m.name,[n.type for n in m.node_tree.nodes] if m.node_tree else []) for m in b.data.materials][:6],flush=True)
for o in meshes:
 if name=='king' and 'scalp groom' in o.name:
  for v in o.data.vertices:
   f=1-.095*math.exp(-((v.co.z-1.75)/.034)**4)
   v.co.x*=f;v.co.y=(v.co.y+.044)*f-.044
 if False:
  for v in o.data.vertices:
   v.co.y-=.001
   v.co.z+=.0015
s.render.engine='CYCLES'
s.cycles.samples=1
s.cycles.use_denoising=False
s.render.fps=24
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Paper')
s.world.color=(.83,.79,.68)
for m in b.data.materials:
 m.use_nodes=True
 t=m.node_tree
 def node(k,*args):
  n=t.nodes.new('ShaderNode'+k)
  for i,a in enumerate(args):
   if isinstance(a,b.types.NodeSocket):t.links.new(a,n.inputs[i])
   elif a is not None:n.inputs[i].default_value=a
  return n
 v=next((n for n in t.nodes if n.type=='VERTEX_COLOR'),None)
 if not v:print("missing",m.name,[n.type for n in t.nodes]);continue
 dot=node('VectorMath',node('NewGeometry').outputs['Normal'],(-.52,-.64,.56))
 dot.operation='DOT_PRODUCT'
 ramp=node('ValToRGB',dot.outputs['Value'])
 r=ramp.color_ramp
 r.interpolation='CONSTANT'
 r.elements[0].color=(.39,.29,.36,1)
 r.elements[1].position=.48
 r.elements[1].color=(1,.96,.89,1)
 r.elements.new(.03).color=(.76,.66,.65,1)
 r.elements.new(.87).color=(1.13,1.06,.98,1)
 ink=node('Math',node('LayerWeight').outputs['Facing'],.69 if 'skin' in m.name else .63)
 ink.operation='GREATER_THAN'
 band=node('MixRGB',ink.outputs[0],ramp.outputs[0],(.11,.08,.12,1))
 col=node('MixRGB',1,v.outputs[0],band.outputs[0]);col.blend_type='MULTIPLY'
 t.links.new(node('Emission',col.outputs[0]).outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
s.timeline_markers.clear();c=b.data.objects.new("Sheet",b.data.cameras.new("Sheet"));s.collection.objects.link(c);s.camera=c;c.data.type="ORTHO";s.render.film_transparent=False
h=rig.pose.bones.get('l-hand')
if not h: raise ValueError('check hand')
s.camera.data.clip_start=.01
s.camera.data.clip_end=50
for i,a in enumerate([0,35,90,180,0,35,90,110]):
 p=Vector((0,0,z*.5 if i<4 else z-.15)) if i!=7 else rig.matrix_world@h.tail
 c.data.ortho_scale=z*1.10 if i<4 else .38 if i<7 else .355
 c.location=p+Vector((5*math.sin(math.radians(a)),-5*math.cos(math.radians(a)),0))
 c.rotation_euler=(p-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=216 if i<4 else 256
 s.render.resolution_y=384 if i<4 else 256
 s.render.filepath=out+str(i)+'.png'
 if i==1:
  b.context.preferences.filepaths.save_version=0
  b.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True,copy=True)
 b.ops.render.render(write_still=True)
