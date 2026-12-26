"""Render only affected opening wide prefix; verify corrected source close tail before reuse."""
import bpy,sys,json
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=4;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
if '--tail-compare' in sys.argv:
 d=P/'opening_corrected_tail_stills';frames=[88,128,146,198,216]
else:
 d=P/'opening_corrected_prefix_frames';frames=range(1,88)
d.mkdir(exist_ok=True)
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();p=d/f'{f:04d}.png'
 if p.exists() and p.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('OPENING_CORRECTED_NATIVE',f,flush=True)
