import bpy,numpy as np
o=bpy.data.objects['Lakshmi continuous woven saree ribbon'];m=o.data
p=np.zeros((len(m.vertices),3),'f');m.vertices.foreach_get("co",p.ravel())
np.save('work/ribbon.npy',p)
print('sample',p[[0,1,40,41,42,82,238,241,-41,-1]].round(3))
for face in list(m.polygons)[:2]:print('facet',list(face.vertices))
for t in m.uv_layers:print('uv',t.name)
