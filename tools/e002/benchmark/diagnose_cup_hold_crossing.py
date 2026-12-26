import bpy,sys,numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;s.frame_set(67);bpy.context.view_layer.update();body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));v,f=mesh(body);kv,kf=mesh(hero);pairs=bvh(v,f).overlap(bvh(kv,kf));print('ACTOR_CROSS',len(pairs))
def classify(o,idx):
 names={g.index:g.name for g in o.vertex_groups};d={}
 for i in idx:
  for g in o.data.vertices[i].groups:d[names[g.group]]=d.get(names[g.group],0)+g.weight
 return sorted(d.items(),key=lambda q:-q[1])[:3]
for a,b in pairs[:10]:print('PAIR',v[f[a]].mean(0).tolist(),kv[kf[b]].mean(0).tolist(),classify(body,f[a]),classify(hero,kf[b]))
