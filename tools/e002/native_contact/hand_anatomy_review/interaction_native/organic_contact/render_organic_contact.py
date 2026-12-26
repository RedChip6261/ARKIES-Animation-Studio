"""Native low-resolution contact diagnostic from real Blender scene.
No full episode, no audio/voice edits. Medium body and purposeful detail cuts."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION';s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.render.use_persistent_data=True;s.cycles.samples=5;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG'
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],b.inputs['Determinator']);L.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(b.outputs['Image'],o.inputs['Image'])
# A stable medium establishes both characters and upper body, then contact
# detail keeps actual whole hands/forearms visible, then medium release.
def view(f,mode=None):
 if mode=='macro' or(mode is None and 64<=f<=96):return Vector((-.137,-.339,.862)),Vector((-.45,.15,.40)),65
 if mode=='medium' or (mode is None and not 49<=f<=102):return Vector((-.08,-.29,1.03)),Vector((-.9,-1.95,.46)),36
 return Vector((-.080,-.305,.925)),Vector((-.52,-.66,.35)),43
full='--motion'in sys.argv
if full:
 frames=range(25,90) if '--until-release' in sys.argv else range(25,121)
else:
 frames=[1,24,48,60,64,82,96,108,120,144]
for f in frames:
 if full:
  pp=Path(f'final_frames/{f:04d}.png')
  if pp.exists() and pp.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.frame_set(f)
 for md in ([None]if full else ['medium']+(['macro','context']if f in [64,82,96]else [])):
  target,dr,lens=view(f,md);cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens
  s.render.filepath=str(Path.cwd()/(f'final_frames/{f:04d}.png'if full else f'sample_views/{f:04d}_{md}.png'));bpy.ops.render.render(write_still=True)
