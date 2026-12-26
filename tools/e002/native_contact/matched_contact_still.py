import bpy,sys,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
label=args[0];frame=int(args[1]);s.frame_set(frame);bpy.context.view_layer.update()
p=json.load(open('cache/props.json'))[0];knot=Vector((p['knot'][0]*.003,-p['knot'][2]*.003,p['knot'][1]*.003))
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=12;s.cycles.use_denoising=False
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION';cam.location=knot+Vector((-.65,-.72,.35));target=knot+Vector((.04,0,.045));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=47
s.render.filepath=str(Path.cwd()/f'matched_{label}.png');bpy.ops.render.render(write_still=True)
