import bpy,json,sys,pathlib
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];report=json.load(open(args[0]));a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');scene=bpy.context.scene
err=0
for r in report['frames_data']:
 scene.frame_set(r['frame']);bpy.context.view_layer.update()
 for side in ['l','r']:
  err=max(err,(a.pose.bones[side+'-foot'].head-Vector(r['feet'][side]['actual'])).length*1000)
print('reopened gait maximum ankle error mm',err,'frames',scene.frame_start,scene.frame_end)
assert err<.001
