import bpy
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;s.frame_set(38);s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION';pot=bpy.data.objects['Pouring pitcher'];cup=bpy.data.objects['Buttermilk cup'];target=(pot.matrix_world.translation+Vector((.07,0,.06))+cup.matrix_world.translation+Vector((0,0,.04)))*.5
for i,d in enumerate([(-.3,-.45,.9),(-.65,.35,.65)]):
 cam.location=target+Vector(d);cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=44;s.render.filepath=str(Path.cwd()/f'pour_final_grip_detail_{i}.png');bpy.ops.render.render(write_still=True)
