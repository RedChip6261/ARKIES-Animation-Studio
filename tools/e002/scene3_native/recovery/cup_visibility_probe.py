import bpy as b, math, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=b.context.scene;O=b.data.objects;s.frame_set(220);b.context.view_layer.update()
def geom(o):
 d=b.context.evaluated_depsgraph_get();ob=o.evaluated_get(d);me=ob.to_mesh();me.calc_loop_triangles();vs=[ob.matrix_world@v.co for v in me.vertices];fs=[tuple(t.vertices) for t in me.loop_triangles];ob.to_mesh_clear();return vs,fs
names=['E002 / 008 • animated geometry','Lakshmi unique elderly female body','Lakshmi connected fitted blouse','Lakshmi continuous woven saree ribbon','S3 brass milk vessel','S3 fitted trembling brass lid','S3 plastered support plinth','S3 clay stove left wall','S3 clay stove right wall','S3 clay stove back wall']
bvh=[BVHTree.FromPolygons(*geom(O[n]),all_triangles=True) for n in names]
pts=geom(O['Buttermilk cup'])[0][::4]
def visible(cam,P):
 d=P-cam;dist=d.length;d.normalize()
 return all((q:=g.ray_cast(cam,d,dist-.001))[0] is None for g in bvh)
results=[]
for x in [-.9,-.65,-.4,-.2,.0,.2,.4,.6,.8]:
 for y in [-1.7,-1.3,-1.05]:
  for z in [1.15,1.35,1.5]:
   c=Vector((x,y,z));score=sum(visible(c,p) for p in pts)/len(pts)
   results.append((score,(x,y,z)))
print('CURRENT',sum(visible(O['S3_03 Krishna waits without sip'].location,p) for p in pts)/len(pts),flush=True)
print('BEST',sorted(results,reverse=True)[:20],flush=True)
