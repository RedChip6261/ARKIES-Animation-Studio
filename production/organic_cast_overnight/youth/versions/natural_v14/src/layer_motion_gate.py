"""Exact actual evaluated shoulder/chest layer contact check. Raw waist-tuck
contacts are reported independently and are never called universal zero clip."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def upper_drape_cross(waist,detail=False):
 drape=next((x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Wardrobe • continuous shoulder and rear fabric')),None)
 if drape is None:return (0,{}, {}) if detail else 0
 def get(ob):
  m=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles();p=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',p.ravel());f=np.array([x.vertices[:]for x in m.loop_triangles],np.int32)
  T=BVHTree.FromPolygons([Vector(x)for x in p],f.tolist(),all_triangles=True,epsilon=0)
  return p,f,T
 p,f,D=get(drape);fc=p[f].mean(1)[:,2]
 upper={};raw={}
 for x in bpy.data.objects:
  if x.type!='MESH' or not x.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic')):continue
  _,_,T=get(x);pairs=D.overlap(T);raw[x.name]=len(pairs);upper[x.name]=sum(fc[i]>waist+.075 for i,j in pairs)
 n=int(sum(upper.values()));upper={k:int(v)for k,v in upper.items()}
 return (n,upper,raw)if detail else n

def belt_and_tunic_crosses(detail=False):
 # Actual loop-triangle intersections of exterior wrap belt vs all three
 # principal clothes, and outer tunic vs underlying lower cloth. Separate from
 # upper shoulder contact and raw interior waist seam intersections.
 def get(ob):
  m=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles();p=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',p.ravel());f=[tuple(t.vertices)for t in m.loop_triangles]
  return BVHTree.FromPolygons([Vector(v)for v in p],f,all_triangles=True,epsilon=0)
 belt=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Wardrobe • fitted cloth belt'))
 tunic=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Wardrobe • flared continuous woven tunic'))
 leg=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Wardrobe • physically separated leg fabric'))
 shirt=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Wardrobe • smoothly tailored collar and sleeves'))
 B=get(belt);T=get(tunic);L=get(leg);S=get(shirt)
 counts={'coat':len(B.overlap(T)),'leg':len(B.overlap(L)),'shirt':len(B.overlap(S))}
 a=sum(counts.values());b=len(T.overlap(L))
 return (a,b,counts) if detail else (a,b)
