import bpy as b
from pathlib import Path
r=Path(__file__).resolve().parent;s=b.context.scene
s.render.resolution_x=240;s.render.resolution_y=426;s.render.resolution_percentage=100
s.cycles.samples=32;s.cycles.use_denoising=False
s.frame_set(1);b.context.view_layer.update()
b.ops.wm.save_as_mainfile(filepath=str(r/'E002_S3_Opening_Stove_V5_ReviewReady_Candidate.blend'))
for f in [1,89,220,273]:
 s.frame_set(f);b.context.view_layer.update()
 s.render.filepath=str(r/f'S3_Stove_V5_F{f:04d}.png')
 b.ops.render.render(write_still=True)
 print('RENDERED',f,flush=True)
