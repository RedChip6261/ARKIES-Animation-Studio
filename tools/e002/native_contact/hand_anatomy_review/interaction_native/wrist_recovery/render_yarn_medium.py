"""Low-resolution native review-only frames, no dialogue/music/full episode."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION';s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],b.inputs['Determinator']);L.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(b.outputs['Image'],o.inputs['Image']);
# Native 24 FPS, wide/medium before/after and hand insert only during
# actual adjustment. Same native actor and garment visibility throughout.
for f in [1,64,82,144]:
 s.frame_set(f)
 if False:target=Vector((-.115,-.336,.868));dr=Vector((-.38,-.55,.70));lens=46
 else:target=Vector((-.08,-.29,1.03));dr=Vector((-.9,-1.95,.46));lens=36
 cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens;s.render.filepath=str(Path.cwd()/f'wrist_recovery/yarn_medium/{f:04d}.png');bpy.ops.render.render(write_still=True)
