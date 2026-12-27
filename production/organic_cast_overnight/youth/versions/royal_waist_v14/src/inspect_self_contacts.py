import bpy,numpy as np,json,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
role=sys.argv[sys.argv.index('--')+1];o=Path(__file__).resolve().parents[1]/'output'/role
ob=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Anatomy'));m=ob.data;m.calc_loop_triangles();p=np.array([tuple(v.co)for v in m.vertices]);f=[tuple(x.vertices)for x in m.loop_triangles];B=BVHTree.FromPolygons([Vector(x)for x in p],f,all_triangles=True,epsilon=0);pairs=[]
for i,j in B.overlap(B):
 if i>=j or set(f[i])&set(f[j]):continue
 v0=p[list(f[i])];v1=p[list(f[j])];a=v0.mean(0);b=v1.mean(0)
 pairs.append(dict(i=i,j=j,polygon0=m.loop_triangles[i].polygon_index,polygon1=m.loop_triangles[j].polygon_index,center0=a.tolist(),center1=b.tolist(),vertices0=list(f[i]),vertices1=list(f[j])))
(o/'skin_self_contact_locations.json').write_text(json.dumps(pairs,indent=2))
print(role,len(pairs))
for x in pairs[:35]:print(x['polygon0'],x['polygon1'],np.round(x['center0'],4),np.round(x['center1'],4))
