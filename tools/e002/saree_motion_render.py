"""Render a bounded native diagnostic action, never an entire episode.
Usage: blender -b Motion_Diagnostic.blend -P this.py -- OUT CAMERA_JSON <angle> <first> <last> [samples]
A separate low-res camera pass is deliberate; no image interpolation.
"""
import bpy,sys,math
from pathlib import Path
import json
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]).resolve();out.mkdir(parents=True,exist_ok=True)
ref=json.loads(Path(a[1]).read_text());angle=float(a[2]);first,last=int(a[3]),int(a[4]);samples=int(a[5]) if len(a)>5 else 4
if last-first+1>192:raise ValueError('Diagnostic only: maximum 8s of authored frames')
s=bpy.context.scene;cam=s.camera;forward=Vector(ref['forward']).normalized();full=Vector(ref['full_target'])
t=math.radians(angle);ray=Vector((forward.x*math.cos(t)-forward.y*math.sin(t),forward.x*math.sin(t)+forward.y*math.cos(t),.025)).normalized()
target=full-forward*.03;target.z=.78
cam.location=target+ray*ref['full_distance']*.86;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(37/2)))
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100
s.render.fps=24;s.cycles.samples=samples;s.cycles.use_denoising=False;s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.frame_start=first;s.frame_end=last
for f in range(first,last+1):
 path=out/f'{f:04d}.png'
 if path.is_file() and path.stat().st_size>3000:continue
 s.frame_set(f);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
 if f%24==0:print('RENDERED',f,flush=True)
