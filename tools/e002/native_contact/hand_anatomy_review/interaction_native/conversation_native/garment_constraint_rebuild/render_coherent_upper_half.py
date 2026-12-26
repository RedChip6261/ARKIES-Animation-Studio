"""Render only scoped 129-frame native24 excerpt after full actual geometry gate."""
import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene
qa=json.loads((P/'full_excerpt_geometry.json').read_text())
assert len(qa)==129 and [r['frame']for r in qa]==list(range(88,217)) and all(r['pass']for r in qa), 'Scoped geometry gate failed; do not render'
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=4;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
out=P/'coherent_excerpt_frames';out.mkdir(exist_ok=True)
for f in range(216,159,-1):
 s.frame_set(f);bpy.context.view_layer.update()
 path=out/f'{f:04d}.png'
 if path.exists() and path.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.render.filepath=str(path);bpy.ops.render.render(write_still=True);print('COHERENT_NATIVE_FRAME',f,flush=True)
