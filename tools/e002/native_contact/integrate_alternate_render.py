import bpy
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;s.frame_set(64);s.render.resolution_x=320;s.render.resolution_y=560;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION';target=Vector((-.08,-.29,1.03));cam.location=target+Vector((-.9,-1.95,.46));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=36
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();l=s.node_tree.links;r=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.6;out=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],b.inputs['Image']);mix=n.new('CompositorNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.5;l.new(r.outputs['Normal'],mix.inputs[1]);l.new(r.outputs['DiffCol'],mix.inputs[2]);l.new(mix.outputs[0],b.inputs['Determinator']);l.new(b.outputs['Image'],out.inputs['Image'])
for label,dr,target,lens,frames in [('side_context',Vector((1.5,-1.65,.35)),Vector((-.18,-.29,1.03)),36,[1,64,114]),('hand_detail',Vector((.45,-.70,.44)),Vector((-.115,-.336,.868)),50,[64,114])]:
 cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens
 for f in frames:
  s.frame_set(f);s.render.filepath=str(Path.cwd()/f'integrated_{label}_{f:03d}.png');bpy.ops.render.render(write_still=True)
