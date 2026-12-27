from mathutils import Vector
from pathlib import Path
import bpy,numpy as np,json
scene=bpy.context.scene
rig=bpy.data.objects['Lakshmi armature']
K=['Lakshmi unique elderly female body','Lakshmi connected fitted blouse','Lakshmi continuous woven saree ribbon']
R=rig.data
for b in R.bones:
 if b.name.startswith('r-finger'):continue
 print(b.name,*[np.array(t).round(4) for t in [b.head_local,b.tail_local]])
rig.animation_data_clear()
rig.matrix_world.identity()
for b in rig.pose.bones:
 for c in b.constraints:c.mute=True
 b.matrix_basis.identity()
print('rig',rig.matrix_world)
R.pose_position='REST'
for k in K:
 o=bpy.data.objects[k]
 if o.data.shape_keys:
  print('keys',k,[(q.name,round(q.value,2)) for q in o.data.shape_keys.key_blocks][:20])
  o.data.shape_keys.animation_data_clear()
  for q in o.data.shape_keys.key_blocks:q.value=0
 o.animation_data_clear()
 print('mods',k,[(m.type,m.show_render,m.show_viewport) for m in o.modifiers])
scene.frame_set(1)
g=bpy.context.evaluated_depsgraph_get()
def arr(obj,key,num,dtype='f'):
 a=np.empty((len(obj),num),dtype);obj.foreach_get(key,a.ravel());return a
for k,n in zip(K,['body','blouse','sari']):
 o=bpy.data.objects[k];print('raw',k, np.array(o.matrix_world).round(2))
 for m in o.modifiers:m.show_viewport=m.show_render
for k,n in zip(K,['body','blouse','sari']):
 o=bpy.data.objects[k];e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.data;me.calc_loop_triangles()
 pos=arr(me.vertices,'co',3);tri=arr(me.loop_triangles,'vertices',3,'i');mi=arr(me.loop_triangles,'material_index',1,'i')
 weights=np.zeros((len(me.vertices),len(R.bones)),np.float32)
 for v in me.vertices:
  for gr in v.groups:
   name=o.vertex_groups[gr.group].name
   if name in R.bones:weights[v.index,R.bones.find(name)]+=gr.weight
 print('DATA',n,len(pos),pos.min(0),pos.max(0),np.bincount(mi.ravel()),float((weights.sum(1)>.02).mean()))
 np.savez('work/'+n+'.npz',p=pos,t=tri,m=mi,b=weights)
json.dump({b.name:[list(b.head_local),list(b.tail_local),b.parent.name if b.parent else '',list(b.matrix_local.to_3x3().col[2])] for b in R.bones},open('work/rig.json','w'))
