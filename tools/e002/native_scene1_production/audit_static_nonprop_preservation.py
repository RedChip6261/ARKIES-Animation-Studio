import bpy,hashlib,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
def hash_nonmilk():
 s=bpy.context.scene;out={}
 for o in s.objects:
  if o.name in ('Buttermilk inside cup','Buttermilk cup','Pouring pitcher'):continue
  # hash native transforms, animation fcurves, shape keys and vertex basis data.
  h=hashlib.sha256()
  def feed(q):h.update(repr(q).encode())
  feed((o.name,o.type,o.parent.name if o.parent else None,tuple(tuple(k) for k in o.matrix_parent_inverse),o.hide_render,o.hide_viewport,tuple(o.location),tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale)))
  if o.type=='CAMERA':feed((o.data.lens,o.data.sensor_fit,o.data.sensor_width,o.data.sensor_height,o.data.dof.use_dof))
  if o.type=='MESH':
   m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);h.update(v.tobytes())
   for k in m.shape_keys.key_blocks if m.shape_keys else []:
    vv=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',vv);h.update(k.name.encode());h.update(vv.tobytes())
  for a in [o,o.data,getattr(o.data,'shape_keys',None)]:
   act=a.animation_data.action if a and a.animation_data and a.animation_data.action else None
   if act:
    for fc in act.fcurves:
     feed((fc.data_path,fc.array_index,fc.extrapolation))
     for k in fc.keyframe_points:feed((tuple(k.co),k.interpolation,tuple(k.handle_left),tuple(k.handle_right),k.handle_left_type,k.handle_right_type))
  out[o.name]=h.hexdigest()
 return out

def pair(src,dst,label,frame):
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False);bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();a=hash_nonmilk()
 bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False);bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();b=hash_nonmilk()
 changed=[k for k in sorted(set(a)|set(b))if a.get(k)!=b.get(k)]
 q={'source':src.name,'candidate':dst.name,'source_objects':len(a),'candidate_objects':len(b),'changed_non_vessel':changed,'pass':not changed}
 print('PRESERVATION',label,q,flush=True);return q
a=pair(P.parent/'benchmark_e002/E002_Opening_Benchmark_Camera_Candidate.blend',P/'E002_Opening_Prop_Continuity_Candidate.blend','opening',1)
b=pair(P.parent/'motion/organic_contact/E002_Organic_Arm_Contact_Final_Review.blend',P/'E002_Thread_Prop_Continuity_Candidate.blend','thread',25)
(P/'opening_thread_nonprop_preservation.json').write_text(json.dumps({'opening':a,'thread':b},indent=2))
