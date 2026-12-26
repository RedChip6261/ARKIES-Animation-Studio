"""Low-resolution native review-only frames, no dialogue/music/full episode."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION';s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],b.inputs['Determinator']);L.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(b.outputs['Image'],o.inputs['Image']);

tag=sys.argv[-1]
r=bpy.data.objects['Lakshmi armature']
for f in [1,49,82,108,144]:
 s.frame_set(f)
 for i,sd in enumerate('lr'):
  # Same target from unchanged bones in both source files.
  e=r.pose.bones[sd+'-forearm'];h=r.pose.bones[sd+'-hand'];target=e.head.lerp(e.tail,.77)+ (h.tail-h.head)*.09
  if sd=='l':dr=Vector((-.33,-.52,.45))
  else:dr=Vector((-.46,-.48,.34))
  cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=68;s.render.filepath=str(Path.cwd()/f'{tag}/{f:04d}_{sd}.png');bpy.ops.render.render(write_still=True)
