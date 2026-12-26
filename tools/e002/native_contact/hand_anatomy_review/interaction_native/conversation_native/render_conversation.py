"""Render independent native conversation only; no full episode."""
import bpy,sys
from pathlib import Path
P=Path(__file__).resolve().parent
s=bpy.context.scene
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.cycles.samples=5;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.use_sequencer=False
# Low-sample denoised treatment on actual source materials; preserve native color.
# Avoid an extra expensive bilateral pass after Cycles denoising.
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],b.inputs['Determinator']);L.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(b.outputs['Image'],o.inputs['Image'])
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'sample' in args:
 out=P/'samples';out.mkdir(exist_ok=True)
 frames=[1,50,76,139,175]
 s.render.resolution_x=240;s.render.resolution_y=426;s.cycles.samples=8
else:
 out=P/'frames';out.mkdir(exist_ok=True)
 start,end=(int(args[0]),int(args[1])) if len(args)>=2 else (1,s.frame_end)
 frames=range(start,end+1)
for f in frames:
 path=out/f'{f:04d}.png'
 if path.exists() and path.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.frame_set(f);s.render.filepath=str(path)
 bpy.ops.render.render(write_still=True)
 print('NATIVE_FRAME_COMPLETE',f,flush=True)
