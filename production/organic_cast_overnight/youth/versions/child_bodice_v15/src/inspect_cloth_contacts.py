import bpy,numpy as np,json,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
role=sys.argv[sys.argv.index('--')+1];o=Path(__file__).resolve().parents[1]/'output'/role
R={}
for ob in bpy.data.objects:
 if ob.type!='MESH' or not ob.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves')):continue
 m=ob.data;m.calc_loop_triangles();p=np.array([tuple(v.co)for v in m.vertices]);f=[tuple(x.vertices)for x in m.loop_triangles];B=BVHTree.FromPolygons([Vector(x)for x in p],f,all_triangles=True,epsilon=0);pairs=[]
 for i,j in B.overlap(B):
  if i>=j or set(f[i])&set(f[j]):continue
  a=p[list(f[i])].mean(0);b=p[list(f[j])].mean(0);pairs.append({'i':i,'j':j,'p0':m.loop_triangles[i].polygon_index,'p1':m.loop_triangles[j].polygon_index,'a':a.tolist(),'b':b.tolist(),'vertices0':list(f[i]),'vertices1':list(f[j])})
 R[ob.name]=pairs
 print(ob.name,len(pairs))
 for x in pairs[:30]:print(np.round(x['a'],4),np.round(x['b'],4))
(o/'principal_cloth_locations.json').write_text(json.dumps(R,indent=2))
