"""Native opening benchmark prefix, every original pose audited. Same source/shot after f87."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
qa=json.loads((P/'opening_prefix_geometry.json').read_text());assert len(qa)==87 and all(q['pass']for q in qa),'opening prefix geometry gate RED'
s=bpy.context.scene;cam=s.camera;s.frame_set(15);bpy.context.view_layer.update();cm=cam.matrix_world.copy();q0=cm.to_quaternion();loc=cm.translation.copy()
objs=[cam,cam.data];old={}
for o in objs:
 a=o.animation_data.action if o.animation_data else None
 if a:old[o.name]=a;a.use_fake_user=True;o.animation_data.action=a.copy();o.animation_data.action.name='Benchmark opening establishing-to-medium '+o.name
def sig(a):return {(fc.data_path,fc.array_index):[float(fc.evaluate(f))for f in range(88,217)]for fc in a.fcurves}
before={n:sig(a)for n,a in old.items()}
for f in range(1,88):
 t=(f-1)/86.;u=t*t*(3-2*t);ln=26.+5.0*u;down=.12-.10*u
 target=loc+q0@Vector((0,0,-1.5))-Vector((0,0,down));cam.location=loc;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(target-loc).to_track_quat('-Z','Y');cam.data.lens=ln
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
after={o.name:sig(o.animation_data.action)for o in objs if o.name in before};mx=0
for n,b in before.items():
 for k,v in b.items():mx=max(mx,max(abs(x-y)for x,y in zip(v,after[n][k])))
assert mx<1e-6,('tail camera altered',mx)
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=4;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Opening_Benchmark_Camera_Candidate.blend'),compress=True)
(P/'opening_camera_authoring.json').write_text(json.dumps({'unchanged_tail_fcurve_max_delta':mx,'native_prefix_frames':[1,87],'source_tail':[88,216],'lens_path_mm':[26,31],'screen_direction':'same source'},indent=2))
d=P/'opening_prefix_frames';d.mkdir(exist_ok=True)
for f in range(1,88):
 s.frame_set(f);bpy.context.view_layer.update();p=d/f'{f:04d}.png'
 if p.exists() and p.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('OPENING_PREFIX_NATIVE',f,flush=True)
