import bpy,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene
s.frame_set(15);bpy.context.view_layer.update();cam=s.camera;cm=cam.matrix_world.copy();lens=cam.data.lens;cam.animation_data_clear();cam.data.animation_data_clear()
# Same screen direction, actor geometry and environment. Establishing view widens on the step.
for f,ln,down,name in [(1,26.,.12,'establish'),(32,30.,.07,'prepare'),(72,33.,0.,'gesture')]:
 s.frame_set(f);bpy.context.view_layer.update();cam.matrix_world=cm
 # Shift optical target down in local camera vertical while preserving position.
 target=cam.location+cam.rotation_quaternion@Vector((0,0,-1.5))-Vector((0,0,down));cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=ln;bpy.context.view_layer.update()
 s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=6;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.filepath=str(P/f'Opening_Camera_F{f:03d}_{name}.png');bpy.ops.render.render(write_still=True);print('CAMERA_TEST',f,ln,down,flush=True)
