import os
exec(open(os.path.join(os.path.dirname(__file__),'start.py')).read())
out=sys.argv[-1]
pos(94)
c=s.camera
print('cam',c.name,c.location,c.data.lens,flush=True)
c.animation_data_clear(); c.data.animation_data_clear()
s.render.resolution_x=240;s.render.resolution_y=426;s.render.resolution_percentage=100
s.render.use_sequencer=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.cycles.samples=5;s.cycles.use_denoising=False
for f in [94,1,128]:
 pos(f);s.render.filepath=os.path.abspath(f'{out}{f}.png');bpy.ops.render.render(write_still=True)
