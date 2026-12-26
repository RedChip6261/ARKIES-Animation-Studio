import bpy
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=6;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.use_sequencer=False
for f,label in [(21,'portrait_lamp'),(90,'krishna_question'),(180,'wide_comparison'),(270,'wrist_comparison'),(445,'second_question'),(550,'elder_response'),(690,'thread_touch'),(800,'portrait_beat'),(1000,'krishna_fear')]:
 s.frame_set(f);bpy.context.view_layer.update();s.render.filepath=str(P/f'S2_F{f:04d}_{label}.png');bpy.ops.render.render(write_still=True);print('S2_STILL',f,label,flush=True)
