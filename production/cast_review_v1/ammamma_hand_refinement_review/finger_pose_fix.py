import bpy,math
from mathutils import Quaternion,Vector
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Lakshmi • 51 controls'];b=r.pose.bones['l-finger-1-1']
def sm(v):v=max(0,min(1,v));return v*v*(3-2*v)
for f in range(273,292):
 s.frame_set(f);amt=math.radians(3.0*sm((f-273)/5)*sm((291-f)/5))
 b.rotation_quaternion=b.rotation_quaternion@Quaternion(Vector((1,0,0)),amt)
 b.keyframe_insert('rotation_quaternion',frame=f,group=b.name)
for fc in r.animation_data.action.fcurves:
 if 'l-finger-1-1' in fc.data_path:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
s.frame_set(136);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('Ammamma_V4_HandRefined_Separated.blend').resolve()),compress=True)
