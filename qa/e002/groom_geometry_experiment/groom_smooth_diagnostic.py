import bpy, pathlib, math
from mathutils import Vector
D=pathlib.Path(__file__).parent
curve=bpy.data.curves['Lakshmi directional sculpted silver flyaway locks'];curve.bevel_depth=.00082
# Remove path discontinuities from projection between overlapping shell panels.
# This retains longitudinal sweep and natural tapered ends.
for k,sp in enumerate(curve.splines):
 coords=[Vector(p.co[:3]) for p in sp.points]
 for n in range(4):
  coords=[coords[i] if i==0 or i==len(coords)-1 else coords[i]*.52+(coords[i-1]+coords[i+1])*.24 for i in range(len(coords))]
 for i,p in enumerate(sp.points):
  v=coords[i]
  # Sparse crown tuft rounds the visual tip while retaining under-groom.
  if k%9==0 and v.z>1.532 and abs(v.x)<.028:
   v.z+=.0014*math.sin(math.pi*i/max(1,len(coords)-1))
  p.co=(*v,1)
for i,mat in enumerate(curve.materials):
 tone=(.077,.093,.116,.134,.158,.179)[i];col=(tone,tone*.985,tone*.955,1)
 mat.diffuse_color=col;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=col
bpy.ops.wm.save_as_mainfile(filepath=str(D/'E002_Ammamma_Smoothed_Groom_Candidate.blend'),compress=True)
# Real source camera and same head-space hero angle at source frames.
s=bpy.context.scene;rig=bpy.data.objects['Lakshmi armature'];orig=s.camera
out=D/'geometry_smooth';out.mkdir(exist_ok=True)
s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100;s.cycles.samples=32;s.cycles.use_denoising=False;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
for label,frame,angle in [('native',96,None),('threequarter',36,32)]:
 s.frame_set(frame);s.camera=orig;bpy.context.view_layer.update()
 if angle is not None:
  b=rig.pose.bones['head'];T=rig.matrix_world@b.matrix@b.bone.matrix_local.inverted();target=T@Vector((0,-.02,1.415));a=math.radians(angle);r=(T.to_3x3()@Vector((math.sin(a),-math.cos(a),.018))).normalized()
  c=bpy.data.objects.new('LOOK DIAG matched camera',bpy.data.cameras.new('LOOK DIAG matched camera'));s.collection.objects.link(c);s.camera=c;c.location=target+r*.83;c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.sensor_fit='VERTICAL';c.data.lens=c.data.sensor_height/(2*math.tan(math.radians(35/2)))
 s.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
