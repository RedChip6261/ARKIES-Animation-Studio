import bpy, numpy as np, pathlib,sys,math
from mathutils import Vector
D=pathlib.Path('/tmp/cast_quality/fast');O=D/'wardrobe_v7_results';O.mkdir(exist_ok=True)
for name,p in [('before',pathlib.Path('/tmp/cast_quality/native/lakshmi_native_expression_rig.blend')),('after',D/'wardrobe_v7_back/lakshmi_formula_final.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene;s.frame_set(s.frame_start);bpy.context.view_layer.update();objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render and not any(k in o.name.lower()for k in ['ground','studio','floor','backdrop','plane'])];pts=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in objs]);lo=pts.min(0);hi=pts.max(0);h=float(hi[2]-lo[2]);bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=h*1.15;target=Vector(((lo[0]+hi[0])*.5,(lo[1]+hi[1])*.5,(lo[2]+hi[2])*.5));s.render.resolution_x=432;s.render.resolution_y=640;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.device='CPU';
 for deg in (0,90,180):
  a=math.radians(deg);cam.location=target+Vector((math.sin(a)*h*2.8,-math.cos(a)*h*2.8,h*.10));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/f'lakshmi_actual_native_{name}_{deg}.jpg');bpy.ops.render.render(write_still=True)
