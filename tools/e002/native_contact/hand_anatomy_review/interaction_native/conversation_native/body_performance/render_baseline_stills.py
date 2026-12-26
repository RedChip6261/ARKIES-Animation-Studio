import bpy
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene
s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=6;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
s.frame_set(15);bpy.context.view_layer.update();cm=s.camera.matrix_world.copy();lens=s.camera.data.lens;s.camera.animation_data_clear();s.camera.data.animation_data_clear()
s.camera.matrix_world=cm;s.camera.data.lens=lens
d=P/'baseline_stills';d.mkdir(exist_ok=True)
for f in [15,72,128]:
 s.frame_set(f);bpy.context.view_layer.update();s.render.filepath=str(d/f'{f:04d}.png');bpy.ops.render.render(write_still=True);print('BASELINE',f,flush=True)
