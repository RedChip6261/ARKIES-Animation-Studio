import bpy,sys,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION';s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.render.use_persistent_data=True;s.cycles.samples=4;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');bl=n.new('CompositorNodeBilateralblur');bl.iterations=2;bl.sigma_color=.055;bl.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],bl.inputs['Determinator']);L.new(rl.outputs['Image'],bl.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(bl.outputs['Image'],o.inputs['Image'])
mode='pour'if '--pour'in sys.argv else 'handoff';full='--motion'in sys.argv;folder=Path.cwd()/(mode+'_frames' if full else mode+'_stills');folder.mkdir(exist_ok=True)
if full:
 frames=range(int(sys.argv[sys.argv.index('--first')+1]) if '--first'in sys.argv else s.frame_start,(int(sys.argv[sys.argv.index('--last')+1]) if '--last'in sys.argv else s.frame_end)+1)
 if mode=='handoff':s.render.resolution_x=144;s.render.resolution_y=256;s.cycles.samples=3
else:frames=([1,25,38,63,96]if mode=='pour'else [25,40,90,144]);s.render.resolution_x=270;s.render.resolution_y=480;s.cycles.samples=8
for f in frames:
 path=folder/f'{f:04d}.png'
 if full and path.exists()and path.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.frame_set(f);bpy.context.view_layer.update();cup=bpy.data.objects['Buttermilk cup'];p=bpy.data.objects['Pouring pitcher'];H=cup.matrix_world.translation+Vector((0,0,.05))
 # Consistent medium establishing shot, then motivated closer insert for the actual stream/cup/lips. No broken hands/framing concealment.
 if mode=='pour':
  if 19<=f<=65:target=(H+p.matrix_world.translation+Vector((0,0,.08)))*.5;dr=Vector((-.45,-1.3,.36));lens=42
  else:target=Vector((-.08,-.29,1.015));dr=Vector((-.9,-1.95,.46));lens=36
 else:
  if 18<=f<=57:target=H+Vector((0,0,.018));dr=Vector((-.5,-.75,.9));lens=44
  elif 75<=f<=112:target=Vector((-.24,-.23,1.18));dr=Vector((.55,-1.10,.30));lens=50
  else:target=Vector((-.08,-.29,1.015));dr=Vector((-.9,-1.95,.46));lens=36
 cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens;s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
