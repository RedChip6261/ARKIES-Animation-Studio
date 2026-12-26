"""Recovery segment renderer, exact source unchanged, original native camera."""
import bpy,sys
from pathlib import Path
P=Path(__file__).resolve().parent
s=bpy.context.scene;s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=4;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
mode='cup' if '--cup' in sys.argv else 'opening'
d=P/(mode+'_recovery_frames');d.mkdir(exist_ok=True)
frames=range(18,90) if mode=='cup' else range(1,217)
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();p=d/f'{f:04d}.png'
 if p.is_file() and p.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('RECOVERED_NATIVE',mode,f,flush=True)

