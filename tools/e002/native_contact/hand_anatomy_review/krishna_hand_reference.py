import bpy
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;s.frame_set(64);bpy.context.view_layer.update();col=next(c for c in s.collection.children if c.name.startswith('Independent Lakshmi'))
for o in col.objects:o.hide_render=True
# Exact existing approved Krishna source geometry, unmoved; isolate actor to
# view hands and record appearance only. This is not a rebuilt animation rig.
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.rotation_mode='QUATERNION';cam.data.sensor_fit='VERTICAL';cam.data.type='PERSP';target=Vector((-.145,-.336,.817));cam.location=target+Vector((-.18,-.42,.68));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=48;s.render.resolution_x=384;s.render.resolution_y=384;s.render.resolution_percentage=100;s.cycles.samples=18;s.cycles.use_denoising=False
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();l=s.node_tree.links;r=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.3;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;l.new(r.outputs['Normal'],mix.inputs[1]);l.new(r.outputs['DiffCol'],mix.inputs[2]);l.new(mix.outputs[0],b.inputs['Determinator']);l.new(r.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');l.new(b.outputs['Image'],o.inputs['Image']);s.render.filepath=str(Path.cwd()/'Krishna_Existing_Hand_Reference.png');bpy.ops.render.render(write_still=True)
