"""Direct Blender Workbench rendering of the saved native file from four views.
No C++/Three.js substitution; separate renderer diagnostic of actual asset."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
role=sys.argv[sys.argv.index('--')+1];o=Path(__file__).resolve().parents[1]/'output'/role
d=json.load(open(o/'native.json'))['design'];h=d['height'];scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=420;scene.render.resolution_y=700;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.display.shading.color_type='VERTEX';scene.display.shading.light='STUDIO';scene.display.shading.studiolight_rotate_z=0.0;scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='BOTH';scene.display.shading.show_object_outline=True
scene.display.shading.background_type='WORLD';scene.world.color=(.12,.12,.12)
cam=scene.camera;cam.data.type='ORTHO';cam.data.ortho_scale=h*1.10;target=Vector((0,0,h*.51))
for i,angle in enumerate([0,45,90,180]):
 a=math.radians(angle);cam.location=target+Vector((math.sin(a)*h*3,-math.cos(a)*h*3,h*.03));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(o/f'native_blender_{i}.png');bpy.ops.render.render(write_still=True)
 print(role,angle,'native Workbench actual image',flush=True)
