import bpy,sys
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'sample' in args:
 out=P/'motion_samples';frames=[15,50,146,198];s.render.resolution_x=240;s.render.resolution_y=426;s.cycles.samples=5
else:
 # Sampling 12 independent native source frames/sec, no interpolation or full-resolution production.
 out=P/'motion_frames_12fps';frames=range(1,217,2);s.render.resolution_x=144;s.render.resolution_y=256;s.cycles.samples=2
s.render.resolution_percentage=100;s.render.use_persistent_data=True;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.use_sequencer=False
# Same cel source compositor as prior native diagnostic.
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],b.inputs['Determinator']);L.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(b.outputs['Image'],o.inputs['Image'])
light=bpy.data.lights.new('Neck recovery dialogue cheek bounce','AREA');light.energy=7;light.shape='DISK';light.size=.85;light.color=(1.,.92,.82);lo=bpy.data.objects.new('Neck recovery dialogue cheek bounce',light);s.collection.objects.link(lo);lo.location=(-.9,-.35,1.65);lo.rotation_euler=(Vector((-.065,-.36,1.30))-lo.location).to_track_quat('-Z','Y').to_euler()
out.mkdir(exist_ok=True);r=bpy.data.objects['Lakshmi armature']
for f in frames:
 path=out/f'{f:04d}.png'
 if path.exists() and path.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.frame_set(f);bpy.context.view_layer.update()
 gap=(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length
 assert gap<.000002,('head joint disconnected',f,gap)
 s.render.filepath=str(path);bpy.ops.render.render(write_still=True);print('FRAME_DONE',f,flush=True)
