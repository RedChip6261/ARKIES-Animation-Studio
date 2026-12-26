import bpy, os,sys,json,math
from mathutils import Quaternion
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];k=bpy.data.objects['Krishna actual source native rig']
a=bpy.data.objects['Lakshmi unique elderly female body'];h=next(o for o in bpy.data.objects if 'animated geometry' in o.name)
def chan(rig,name,prop):
 path=rig.pose.bones[name].path_from_id(prop)
 return [rig.animation_data.action.fcurves.find(path,index=i) for i in range(4 if prop=='rotation_quaternion' else 3)]
results={}
for actor,rig,n,m,mesh,shape in [('Lakshmi',r,'neck','head',a,'Measured jaw opening'),('Krishna',k,'Neck','Head',h,'D01_D02 • jaw')]:
 q=chan(rig,n,'rotation_quaternion');p=chan(rig,m,'rotation_quaternion')
 key=mesh.data.shape_keys.key_blocks[shape]
 fc=mesh.data.shape_keys.animation_data.action.fcurves.find(key.path_from_id('value'))
 frames=[];last=[None,None]
 for f in range(1,217):
  row=[f,round(fc.evaluate(f),6)]
  for i,cc in enumerate([q,p]):
   qq=Quaternion([c.evaluate(f) for c in cc]).normalized()
   row.extend([round(math.degrees(qq.to_swing_twist('Y')[1]),6),round(math.degrees(last[i].rotation_difference(qq).angle),6) if last[i] else 0])
   last[i]=qq
  frames.append(row)
 results[actor]=frames
Path('channels.json').write_text(json.dumps({'keys':['native_frame','jaw','neck_twist_deg','neck_step_deg','head_twist_deg','head_step_deg'],'actors':results}))
