import bpy,sys
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene;tag=sys.argv[-1];cam=s.camera;cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.cycles.samples=8;s.cycles.use_denoising=False
for frame in [36,40,52]:
 s.frame_set(frame);bpy.context.view_layer.update();s.render.filepath=str(P/f'{tag}_medium_{frame}.png');bpy.ops.render.render(write_still=True)
# Additional exact close view with all actor geometry retained. Same camera
# transform on both native scenes, no source/garment visibility masking.
s.frame_set(36);cam.animation_data_clear();cam.data.animation_data_clear();cam.rotation_mode='QUATERNION';cam.data.sensor_fit='VERTICAL';target=Vector((-.026,-.161,.918));cam.location=target+Vector((-.45,-.7,.12));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=60;s.render.filepath=str(P/f'{tag}_detail_36.png');bpy.ops.render.render(write_still=True)
