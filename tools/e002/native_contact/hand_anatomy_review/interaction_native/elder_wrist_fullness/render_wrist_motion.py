"""Low-resolution native review-only frames, no dialogue/music/full episode."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION';s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=5;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],b.inputs['Determinator']);L.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(b.outputs['Image'],o.inputs['Image']);


r=bpy.data.objects['Lakshmi armature'];s.frame_set(82);bpy.context.view_layer.update()
# Fixed camera covers the whole elder forearm/hand action, not just a flattering wrist crop.
pts=[r.pose.bones[sd+'-forearm'].head for sd in 'lr']+[r.pose.bones[sd+'-hand'].tail for sd in 'lr']
target=sum(pts,Vector())/len(pts)+Vector((0,-.025,.015));dr=Vector((-.55,-.95,.5))
cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=39
for f in (range(64,112) if '--motion' in sys.argv else [82]):
 s.frame_set(f);s.render.filepath=str(Path.cwd()/f'motion_frames/{f:04d}.png');bpy.ops.render.render(write_still=True)
