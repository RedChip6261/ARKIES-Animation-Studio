import bpy as b, math,sys
from mathutils import Vector
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=3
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
 v=next(n for n in t.nodes if n.type=='VERTEX_COLOR')
 dot=node('VectorMath',node('NewGeometry').outputs['Normal'],(-.52,-.64,.56))
 dot.operation='DOT_PRODUCT'
 ramp=node('ValToRGB',dot.outputs['Value'])
 r=ramp.color_ramp
 r.interpolation='CONSTANT'
 r.elements[0].color=(.44,.35,.42,1)
 r.elements[1].position=.48
 r.elements[1].color=(1,.96,.89,1)
 r.elements.new(.03).color=(.76,.66,.65,1)
 r.elements.new(.87).color=(1.13,1.06,.98,1)
 ink=node('Math',node('LayerWeight').outputs['Facing'],.82 if 'skin' in m.name else .74)
 ink.operation='GREATER_THAN'
 band=node('MixRGB',ink.outputs[0],ramp.outputs[0],(.11,.08,.12,1))
 col=node('MixRGB',1,v.outputs[0],band.outputs[0]);col.blend_type='MULTIPLY'
 t.links.new(node('Emission',col.outputs[0]).outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
c=s.camera;c.data.type='ORTHO'
rig=next(o for o in s.objects if o.type=='ARMATURE')
h=rig.pose.bones['l-palm']
print('PALM',rig.matrix_world@h.tail)
for i,a in enumerate([0,35,90,180,0,35,90,115]):
 p=Vector((0,0,.9 if i<4 else 1.655)) if i!=7 else rig.matrix_world@h.tail
 c.data.ortho_scale=1.94 if i<4 else .39 if i<7 else .32
 c.location=p+Vector((5*math.sin(math.radians(a)),-5*math.cos(math.radians(a)),0))
 c.rotation_euler=(p-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=270 if i<4 else 320
 s.render.resolution_y=480 if i<4 else 320
 s.render.filepath=sys.argv[-1]+str(i)+'.png'
 b.ops.render.render(write_still=True)
