"""Native receipt-to-settle S2 B3 with no sip, camera shows real hands then held cup and actors."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;s=bpy.context.scene;c=bpy.data.objects['Buttermilk cup'];cam=s.camera
qa=json.loads((P/'handoff_all_no_sip_v2_qa.json').read_text());assert len(qa)==37 and all(not any(q['over'].values())and not any(v for b in q['rings']for k,v in b.items()if k!='gap_mm')for q in qa),'cup native geometry red'
lq=json.loads((P/'handoff_liquid_plane_all_qa.json').read_text());assert len(lq)==72 and all(q['world_plane_z_spread_mm']<.01 and q['min_actual_outer_wall_margin_mm']>0 for q in lq),'cup liquid red'
for o in (cam,cam.data):
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True
 if o.animation_data:o.animation_data_clear()
cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
for f in [18,52,53,89]:
 s.frame_set(f);bpy.context.view_layer.update()
 if f<=52:target=c.matrix_world.translation+Vector((0,0,.068));dr=Vector((-.5,-.75,.9));lens=44
 else:target=Vector((-.13,-.29,1.00));dr=Vector((-.25,-1.70,.75));lens=35
 cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');bl=n.new('CompositorNodeBilateralblur');bl.iterations=2;bl.sigma_color=.055;bl.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],bl.inputs['Determinator']);L.new(rl.outputs['Image'],bl.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(bl.outputs['Image'],o.inputs['Image'])
s.render.use_sequencer=False;s.render.resolution_percentage=100;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.resolution_x=180;s.render.resolution_y=320;s.cycles.samples=4
s.frame_set(18);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Cup_Handoff_NoSip_Directed_V2_Candidate.blend'),compress=True)
if '--stills' in sys.argv:
 d=P/'cup_no_sip_stills_v2';d.mkdir(exist_ok=True);s.render.resolution_x=270;s.render.resolution_y=480;s.cycles.samples=6;frames=[18,32,52,70,89]
else:d=P/'cup_no_sip_frames';d.mkdir(exist_ok=True);frames=range(18,90)
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();p=d/f'{f:04d}.png'
 if p.exists()and p.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('CUP_BENCHMARK_NATIVE',f,flush=True)
