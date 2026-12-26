import bpy
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene;s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=6;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
d=P/'stills_v2_matched';d.mkdir(exist_ok=True)
pairs=[(15,True),(72,True),(128,True),(146,False),(176,True),(216,True)]
cams={}
for f,_ in pairs:
 s.frame_set(f);bpy.context.view_layer.update();cams[f]=(s.camera.matrix_world.copy(),s.camera.data.lens)
s.camera.animation_data_clear();s.camera.data.animation_data_clear()
# Exact source-native camera for f146 and same wide camera at other frames as nonproduction diagnostic.
for f,wide in pairs:
 s.frame_set(f);bpy.context.view_layer.update()
 cm,lens=cams[15 if wide else f];s.camera.matrix_world=cm;s.camera.data.lens=lens;bpy.context.view_layer.update()
 s.render.filepath=str(d/f'{f:04d}_{"wide" if wide else "cut"}.png');bpy.ops.render.render(write_still=True);print('STILL_DONE',f,flush=True)
