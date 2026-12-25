import bpy, json, math
from pathlib import Path
from mathutils import Quaternion
P=Path(__file__).parent
body=bpy.data.objects['Tata continuous aged anatomy'];rig=bpy.data.objects['Tata skeleton']
def coords():
 dg=bpy.context.evaluated_depsgraph_get(); ob=body.evaluated_get(dg); m=ob.to_mesh(); result=[v.co.copy() for v in m.vertices];ob.to_mesh_clear();return result
bpy.context.view_layer.update();a=coords();pb=rig.pose.bones['L Shoulder'];old=pb.rotation_quaternion.copy();pb.rotation_quaternion=old@Quaternion((0,0,1),math.radians(6));bpy.context.view_layer.update();b=coords();changes=[(x-y).length for x,y in zip(a,b)];pb.rotation_quaternion=old
r={'body_vertices':len(body.data.vertices),'body_faces':len(body.data.polygons),'body_armature_modifier':any(m.type=='ARMATURE' and m.object==rig for m in body.modifiers),'bone_count':len(rig.data.bones),'weighted_vertices':sum(bool(v.groups) for v in body.data.vertices),'max_weight_sum_error':max(abs(sum(g.weight for g in v.groups)-1) for v in body.data.vertices),'motion_probe_changed_vertices':sum(d>1e-5 for d in changes),'motion_probe_max_displacement_m':max(changes),'clothing_skinning':False,'animation_approved':False}
print(json.dumps(r,indent=2));(P/'rig-check.json').write_text(json.dumps(r,indent=2))
