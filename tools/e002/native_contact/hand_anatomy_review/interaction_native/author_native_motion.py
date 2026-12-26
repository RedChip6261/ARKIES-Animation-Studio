"""Bake native pose channels and actual shape-key animation. Diagnostic only."""
import bpy,sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from perform_two_actors import NativeInteraction
s=bpy.context.scene;P=NativeInteraction(s);hidden={o.name:o.hide_viewport for o in s.objects};prev={};rows=[]
for o in s.objects:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update()
for f in range(1,145):
 s.frame_set(f);data=P._solve(f);rows.append(data)
 for rig in (P.r,P.kr):
  for pb in rig.pose.bones:
   if pb.rotation_mode!='QUATERNION':m=pb.matrix_basis.copy();pb.rotation_mode='QUATERNION';pb.matrix_basis=m
   q=pb.rotation_quaternion.copy();key=(rig.name,pb.name)
   if key in prev and q.dot(prev[key])<0:q.negate();pb.rotation_quaternion=q
   prev[key]=q.copy()
   for prop in ('location','rotation_quaternion','scale'):pb.keyframe_insert(prop,frame=f,group=pb.name)
 for keyname in ('Actual free black yarn pull','Actual free black yarn settle'):P.keys[keyname].keyframe_insert('value',frame=f)
 for ob in (P.body,P.proxy):
  if not ob.data.shape_keys:continue
  for k in ob.data.shape_keys.key_blocks:
   if k.name in ('Natural eyelid blink','Worried quiet expression','Warm reassurance expression'):k.keyframe_insert('value',frame=f)
 if f%12==0:print('AUTHORED',f,flush=True)
for o in s.objects:o.hide_viewport=hidden[o.name]
s.frame_start=1;s.frame_end=144;s.render.fps=24;s.render.fps_base=1;s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Native_Wrist_Interaction_Diagnostic.blend'));Path('native_authored_timeline.json').write_text(json.dumps(rows,indent=2))
