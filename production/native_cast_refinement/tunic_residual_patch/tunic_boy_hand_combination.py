"""Solve native hand/waist cloth clearance by combined articulation, not hiding fingers."""
import bpy,numpy as np,sys,pathlib,json,math,re,itertools
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in s.objects if o.type=='MESH'and ('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
cloth=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('layer_0','layer_1','hem')]
norm=lambda n:re.sub('[^a-z0-9]','',n.lower());hand,thumb=[next(b for b in arm.pose.bones if norm(b.name)==n)for n in ['rhand','rfinger11']]
rows=[]
for f in (22,23,24):
 s.frame_set(f);bpy.context.view_layer.update();base=[b.matrix_basis.copy()for b in (hand,thumb)];ts=[tree(v,F)for ob in cloth for v,F,e in [geom(ob)]]
 def cnt():
  bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);return [len(t.overlap(bt))for t in ts]
 old=cnt();best=(sum(old),0,None,old)
 # low-amplitude wrist and thumb rotations first. Joint axes are actual native local axes.
 candidates=[(wa,w,ta,t)for wa in ['X','Y','Z']for w in [-8,-4,4,8]for ta in ['X','Y','Z']for t in [-20,-12,12,20]]
 candidates.sort(key=lambda q:abs(q[1])+.55*abs(q[3]))
 for wa,w,ta,t in candidates:
  hand.matrix_basis=base[0]@Matrix.Rotation(math.radians(w),4,wa);thumb.matrix_basis=base[1]@Matrix.Rotation(math.radians(t),4,ta);c=cnt();cost=abs(w)+.55*abs(t)
  if (sum(c),cost)<best[:2]:best=(sum(c),cost,[wa,w,ta,t],c);print('BETTER',f,best,flush=True)
  if not best[0]:break
 for b,m in zip((hand,thumb),base):b.matrix_basis=m
 row={'frame':f,'before':old,'after':best[3],'combination':best[2]};rows.append(row);print('BEST',row,flush=True)
out.write_text(json.dumps(rows,indent=2))
