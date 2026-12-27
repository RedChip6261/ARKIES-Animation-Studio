import bpy,numpy as np,sys,json
from pathlib import Path
s=bpy.context.scene
o=bpy.data.objects['Lakshmi armature'];a=o.animation_data.action;print('ACTION',a.name)
for n in ['r-hand','l-hand']:
 for f in (770,803,816,833,853,869,883,900,925):
  s.frame_set(f);print('HAND',n,f,np.round(o.matrix_world@o.pose.bones[n].head,3),flush=True)
for f in [836]:
 s.frame_set(f)
 for k in ('Lakshmi unique elderly female body','Lakshmi connected fitted blouse','E002 / 008 • animated geometry'):
  ob=bpy.data.objects[k].evaluated_get(bpy.context.evaluated_depsgraph_get());g={v.index:v.name for v in ob.vertex_groups}
  ar=np.zeros((len(ob.data.vertices),7),'f')
  for i,v in enumerate(ob.data.vertices):
   for j in v.groups:
    b=g.get(j.group,'')
    if b[:2] in ['l-','r-']:
     side=0 if b[0]=='l' else 3
     ix={'upper_arm':0,'forearm':1,'hand':2}.get(b[2:],-1)
     if ix<0 and ('finger' in b or 'thumb' in b):ix=2
     if ix>=0:ar[i,side+ix]+=j.weight
  print('ARM',k,ar.shape,ar.sum(axis=0),[n for n in g.values()if 'l-' in n][:16],flush=True)
  np.save('assets/'+k.split()[1].replace('/','actor')+'_weights.npy',ar)
