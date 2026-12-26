"""Corrected native thread action with validated stool prop placement.
Original approved hand contact action unchanged; representative coverage only."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;s=bpy.context.scene;cam=s.camera
for o in (cam,cam.data):
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True
 if o.animation_data:o.animation_data_clear()
cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');bl=n.new('CompositorNodeBilateralblur');bl.iterations=2;bl.sigma_color=.055;bl.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],bl.inputs['Determinator']);L.new(rl.outputs['Image'],bl.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(bl.outputs['Image'],o.inputs['Image'])
s.render.use_sequencer=False;s.render.resolution_percentage=100;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.resolution_x=180;s.render.resolution_y=320;s.cycles.samples=4
d=P/'thread_benchmark_frames';d.mkdir(exist_ok=True)
if '--stills'in sys.argv:
 d=P/'thread_corrected_stills';d.mkdir(exist_ok=True);s.render.resolution_x=270;s.render.resolution_y=480;s.cycles.samples=6;frames=[25,48,72,96,120]
else:frames=range(25,121)
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update()
 if 64<=f<=96:target=Vector((-.137,-.339,.862));dr=Vector((-.45,.15,.40));lens=65
 elif not 49<=f<=102:target=Vector((-.08,-.29,1.03));dr=Vector((-.9,-1.95,.46));lens=36
 else:target=Vector((-.080,-.305,.925));dr=Vector((-.52,-.66,.35));lens=43
 cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens;bpy.context.view_layer.update();path=d/f'{f:04d}.png'
 if path.exists() and path.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.render.filepath=str(path);bpy.ops.render.render(write_still=True);print('THREAD_CORRECTED_NATIVE',f,flush=True)
