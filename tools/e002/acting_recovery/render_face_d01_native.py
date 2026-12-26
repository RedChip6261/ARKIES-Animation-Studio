import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene;qa=json.loads((P/'face_motion_geometry.json').read_text());assert len(qa)==96 and all(q['pass']for q in qa)
d=P/'face_d01_native_frames';d.mkdir(exist_ok=True)
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=4;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
for f in range(10,106):
 s.frame_set(f);bpy.context.view_layer.update();p=d/f'{f:04d}.png'
 if p.exists() and p.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('FACE_NATIVE',f,flush=True)
