import bpy as b,sys,json,os,numpy as np
from mathutils.bvhtree import BVHTree
for k in sys.argv[sys.argv.index('--')+1:]:
 b.ops.wm.open_mainfile(filepath=os.path.abspath('r3/'+k+'.blend'))
 s=b.context.scene
 objs=[o for o in s.objects if o.type=='MESH']
 body=next(o for o in objs if 'Body and hands' in o.name or 'Anatomy' in o.name)
 garment=[o for o in objs if o.name.startswith(('Wardrobe','02 ','031','032','Royal')) and not any(x in o.name for x in ['bangle','ring','clasp','edging','piping','trim','bundle'])]
 result={}
 for f in [1,29,52,66,87,120]:
  s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
  bt=BVHTree.FromObject(body,dg)
  row={}
  for o in garment:
   gt=BVHTree.FromObject(o,dg);pairs=bt.overlap(gt);row[o.name]=len(pairs)
  me=body.evaluated_get(dg).data
  v=[p.co.copy() for p in me.vertices]
  faces=[p.vertices[:] for p in me.polygons]
  # Discard ring-neighbour triangles before counting true self crossings.
  for side in [-1,1]:
   h=[p for p in faces if all(v[i].x*side>(.15 if k=='lakshmi' else .20) and .51<v[i].z<1.13 for i in p)]
   ht=BVHTree.FromPolygons(v,h)
   row['hand_self_'+str(side)]=sum(1 for i,j in ht.overlap(ht) if i<j and not set(h[i]).intersection(h[j]))
  result[f]=row
  if k=='ila' and f==1:
   for o in [body]+garment:
    a=np.array([v.co[:] for v in o.evaluated_get(dg).data.vertices])
    for z in [.87,.90,.92,.94,.96,.98,1.]:
     d=a[abs(a[:,2]-z)<.012];d=d[abs(d[:,0])<.24]
     if len(d):print('PROFILE',o.name[:18],z,d.min(0).round(3),d.max(0).round(3),flush=True)
 json.dump(result,open('r3/'+k+'.json','w'),indent=2)
