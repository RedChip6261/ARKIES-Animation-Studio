import bpy,json
from pathlib import Path
from mathutils import Vector,Quaternion
s=bpy.context.scene;Q=json.load(open('pour_bands_fit.json'))
for sd,d in Q.items():
 assert d['crossings']==0;p=d['shift'];R=Quaternion((0,1,0),p[3]).to_matrix()
 for o in s.objects:
  if o.name.startswith(sd+' aged brass bangle'):o.location+=Vector(p[:3]);o.rotation_euler=(R@o.rotation_euler.to_matrix()).to_euler()
bpy.context.view_layer.update();s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(Path('E002_Native_Pour_Final_Review.blend').resolve()),compress=True)
