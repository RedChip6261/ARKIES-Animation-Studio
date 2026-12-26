import bpy,pathlib,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT=pathlib.Path(__file__).parent;s=bpy.context.scene;cam=s.camera
cam.animation_data_clear();cam.data.animation_data_clear();cam.constraints.clear()
cam.location=Vector((-.62,-3.4,1.43));cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(Vector((-.13,-.10,.91))-cam.location).to_track_quat('-Z','Y');cam.data.lens=35
s.render.resolution_x=240;s.render.resolution_y=426;s.render.resolution_percentage=100
if s.render.engine=='CYCLES':s.cycles.samples=4
h=bpy.data.objects['E002 / 008 • animated geometry'];elder=bpy.data.objects['Lakshmi unique elderly female body']
for f in (1,18,36):
 s.frame_set(f);bpy.context.view_layer.update()
 for o in (h,elder):
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();a=np.array([world_to_camera_view(s,cam,ev.matrix_world@p.co) for p in m.vertices]);ev.to_mesh_clear();print(f,o.name,'projection XY min/max',a[:,:2].min(0),a[:,:2].max(0),flush=True)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'E002_Krishna_Arrival_Step_Sit_V3_REVIEW.blend'))
for f in (1,18,36):
 s.frame_set(f);s.render.filepath=str(OUT/f'arrival_v3_{f:02d}.png');bpy.ops.render.render(write_still=True)
