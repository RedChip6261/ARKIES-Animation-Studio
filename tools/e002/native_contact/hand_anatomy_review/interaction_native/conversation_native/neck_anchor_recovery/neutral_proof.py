import bpy
from mathutils import Quaternion
from pathlib import Path
P=Path(__file__).resolve().parent
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];e=bpy.data.objects['Lakshmi unique elderly female body']
# Exact source neutral rotation sampled from approved motion checkpoint at frame 25.
r.pose.bones['head'].rotation_mode='QUATERNION';r.pose.bones['head'].rotation_quaternion=Quaternion((0.9935835599899292,0.11266150325536728,0.0084987198933959,-0.005193375516682863));r.pose.bones['head'].location=(0,0,0)
for k in e.data.shape_keys.key_blocks:
 if k.name!='Basis':k.value=0
bpy.context.view_layer.update();print('NEUTRAL JOINT GAP MM',(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length*1000,flush=True)
s.render.filepath=str(P/'connected_head_stills'/'Neutral_Connected_Head.png');bpy.ops.render.render(write_still=True)
