import bpy,hashlib,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(15);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];b=bpy.data.objects['Lakshmi unique elderly female body'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
def digest(o):
 a=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',a.ravel());return hashlib.sha256(a.tobytes()).hexdigest()
out={'body_basis_sha256':digest(b),'skin_basis_sha256':digest(skin),'bones':{},'head_gap_mm':1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length}
for name in ['head','neck']:
 a=r.pose.bones[name];out['bones'][name]={'location':list(a.location),'rotation_quaternion':list(a.rotation_quaternion),'scale':list(a.scale),'bone_local':list(np.array(a.bone.matrix_local).ravel())}
(P/'latest_identity_reference.json').write_text(json.dumps(out,indent=2));print(out,flush=True)
