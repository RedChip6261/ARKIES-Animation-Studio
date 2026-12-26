"""Evaluate native diagnostic cloth contact frame-by-frame, no rendering."""
import sys,json,bpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);first,last=int(a[1]),int(a[2])
s=bpy.context.scene;c=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
cloth=next(o for o in c.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render)
skin=next(o for o in c.objects if o.name.startswith('Lakshmi master collision reference'))
shirt=next(o for o in c.objects if o.name.startswith('Lakshmi connected fitted blouse'))
rig=next(o for o in c.objects if o.type=='ARMATURE')
seat=next((o for o in s.objects if o.name.startswith('Diagnostic seat support')),None)
def mesh(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh()
 try:
  v=[e.matrix_world@p.co for p in m.vertices];p=[tuple(f.vertices) for f in m.polygons];return v,p,BVHTree.FromPolygons(v,p)
 finally:e.to_mesh_clear()
s.frame_set(1);bpy.context.view_layer.update();feet={x:rig.pose.bones[x+'-foot'].head.copy() for x in ('l','r')}
rows=[];prev=None
for f in range(first,last+1):
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 v,p,t=mesh(cloth,dg);_,_,bt=mesh(skin,dg);_,_,ht=mesh(shirt,dg)
 edge=max((v[x]-v[y]).length for face in p for x,y in zip(face,face[1:]+face[:1]))
 speed=max((x-y).length for x,y in zip(v,prev)) if prev else 0;prev=v
 row={'frame':f,'saree_skin':len(t.overlap(bt)),'blouse_skin':len(ht.overlap(bt)),'saree_blouse':len(t.overlap(ht)),'max_edge_m':edge,'max_frame_motion_m':speed,'cloth_z_min':min(x.z for x in v),'max_ankle_drift_m':max((rig.pose.bones[x+'-foot'].head-feet[x]).length for x in ('l','r'))}
 if seat:
  _,_,sr=mesh(seat,dg);row['cloth_support_pairs']=len(t.overlap(sr));row['skin_support_pairs']=len(bt.overlap(sr))
 rows.append(row)
 if f%6==0 or f==last:print('FRAME QA',row,flush=True)
out.write_text(json.dumps({'scope':'actual evaluated native action; body/blouse/cloth and optional seat overlap pairs; no claim self-contact all clear','first':first,'last':last,'rows':rows},indent=2)+'\n')
