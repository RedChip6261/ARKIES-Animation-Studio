"""3s native 24fps matched full-acting D01 excerpt; run only after 96/96 gate."""
import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent;qa=json.loads((P/'pallu_blouse_combined_audit.json').read_text());assert len(qa)==96 and all(r['pass']for r in qa)
s=bpy.context.scene;d=P/'matched_acting_frames';d.mkdir(exist_ok=True);s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=4;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
for f in range(16,88):
 s.frame_set(f);bpy.context.view_layer.update();p=d/f'{f:04d}.png';s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('ACTING_NATIVE',f,flush=True)
