import bpy
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;s=bpy.context.scene;cam=s.camera
m=bpy.data.materials['Exact father painting matte pigment'];nt=m.node_tree
tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE');out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
em=nt.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=.65;nt.links.new(tex.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
for name,col in [('Faded painted hand light',(.38,.19,.073)),('Faded painted hand umber',(.27,.11,.038)),('Old handpaint contour',(.045,.016,.006))]:
 nt=bpy.data.materials[name].node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*col,1);em.inputs[1].default_value=.75;nt.links.new(em.outputs[0],out.inputs[0])
for o in s.objects:
 if o.name.startswith(('Candidate painted father hand','Portrait finger brush line','Original-style sleeve edge')):
  for v in o.data.vertices:
   v.co.x=.055+(v.co.x-.055)*.72;v.co.z=.045+(v.co.z-.045)*.72
for name,col in [('Worn teak edge',(.16,.065,.022)),('Scene2 shrine old teak',(.095,.034,.014))]:
 m=bpy.data.materials[name];m.diffuse_color=(*col,1);m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*col,1)
ranges=[(1,55),(352,403),(783,832)]
for d in (cam,cam.data):
 for fc in d.animation_data.action.fcurves:
  for pt in list(fc.keyframe_points):
   if any(a<=pt.co.x<=b for a,b in ranges):fc.keyframe_points.remove(pt,fast=True)
  fc.update()
T0=Vector((.515,-.49,.84));L0=T0+Vector((-.25,-.75,.14));T1=Vector((-.32,-.16,1.22));L1=T1+Vector((-.24,-1.18,.14))
def pk(f,target,loc,lens):
 cam.location=loc;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(target-loc).to_track_quat('-Z','Y');cam.data.lens=lens
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
for f in sorted({1,55,*range(1,56,3)}):
 u=max(0,min(1,((f-1)/24-1.05)/1.20));u=u*u*(3-2*u);pk(f,T0.lerp(T1,u),L0.lerp(L1,u),42+10*u)
for a,b in ranges[1:]:
 pk(a,T0,L0,43);pk(b,T0+Vector((0,0,.015)),L0+Vector((0,.015,0)),43.5)
for d in (cam,cam.data):
 for fc in d.animation_data.action.fcurves:
  for p in fc.keyframe_points:
   if any(a<=p.co.x<=b for a,b in ranges):p.interpolation='LINEAR'
s.frame_set(21);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Scene2_Portrait_Visual_CANDIDATE.blend'),compress=True)
print('PORTRAIT_VISUAL_SAVED',flush=True)
