import bpy as b,numpy as np,os,sys,json
from mathutils.bvhtree import BVHTree
for k in sys.argv[sys.argv.index('--')+1:]:
 b.ops.wm.open_mainfile(filepath=os.path.abspath('r3/'+k+'.blend'))
 s=b.context.scene
 body=next(o for o in s.objects if 'Body and hands' in o.name or 'Anatomy' in o.name)
 names=[x.name.lower() for x in body.vertex_groups]
 idx={i for i,n in enumerate(names) if any(q in n for q in ['finger','hand','palm'])}
 hv={v.index for v in body.data.vertices if any(g.group in idx and g.weight>.05 for g in v.groups)}
 faces=[tuple(p.vertices) for p in body.data.polygons];hand={i for i,p in enumerate(faces) if hv.intersection(p)}
 assert hand
 out={'hand_faces':len(hand),'samples':{}}
 for f in sorted({1,12,24,30,37,42,48,51,54,60,65,72,78,84,96,108,120}):
  s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
  tree=BVHTree.FromObject(body,dg)
  overlaps=tree.overlap(tree)
  out['samples'][f]=sum(1 for i,j in overlaps if i<j and (i in hand or j in hand) and not set(faces[i]).intersection(faces[j]))
 json.dump(out,open('r3/'+k+'_hands.json','w'),indent=2)
