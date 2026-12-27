import bpy,numpy as np,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];o=Path(__file__).resolve().parents[1]/'output'/role
body=next(ob for ob in bpy.data.objects if ob.type=='MESH' and ob.name.startswith('Anatomy'))
def tree(ob):
 m=ob.data;m.calc_loop_triangles();p=np.array([tuple(v.co)for v in m.vertices]);f=[tuple(v.vertices)for v in m.loop_triangles]
 return p,f,BVHTree.FromPolygons([Vector(x)for x in p],f,all_triangles=True,epsilon=0)
bp,bf,bt=tree(body);r={}
for ob in bpy.data.objects:
 if ob.type!='MESH' or not ob.name.startswith(('Wardrobe','Royal','Envoy','Athlete')):continue
 p,f,t=tree(ob);pairs=bt.overlap(t)
 if not pairs:continue
 r[ob.name]=[]
 for i,j in pairs:
  a=bp[list(bf[i])].mean(0);b=p[list(f[j])].mean(0);r[ob.name].append({'body_triangle':i,'garment_triangle':j,'body_center':a.tolist(),'garment_center':b.tolist(),'vertices':list(f[j])});print(ob.name,np.round(a,5),np.round(b,5),flush=True)
(o/'body_cloth_triangle_locations.json').write_text(json.dumps(r,indent=2))
