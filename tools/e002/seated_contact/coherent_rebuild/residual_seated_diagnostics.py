import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent;src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update();skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));r=bpy.data.objects['Lakshmi armature'];cloth=bpy.data.objects['Seated coherent continuous saree surface'];shirt=bpy.data.objects['Seated coherent fitted maroon blouse'];sv,sf,*_=evaluated(skin);sb=bvh(sv,sf)
G={g.index:g.name for g in skin.vertex_groups};names=[]
for v in skin.data.vertices:
 g=max(v.groups,key=lambda x:x.weight)if v.groups else None;names.append(G[g.group]if g else '')
names=np.array(names)
row=np.empty(len(cloth.data.vertices),np.float32);cloth.data.attributes['source continuous row'].data.foreach_get('value',row)
for o in [shirt,cloth]:
 for st in [-1,0]:
  v,f,*_=evaluated(o,st);b=bvh(v,f);q=np.array(b.overlap(b),dtype=int).reshape(-1,2);q=q[q[:,0]<q[:,1]];a=f[q[:,0]];c=f[q[:,1]];q=q[~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))]
  pp=np.array(b.overlap(sb),dtype=int).reshape(-1,2)
  skin_count={};skin_pts={}
  for a,b0 in pp:
   n=names[sf[b0][0]];k=n;skin_count[k]=skin_count.get(k,0)+1;skin_pts.setdefault(k,[]).extend(v[f[a]].tolist())
  print('OBJ',o.name,'stage',st,'skin',len(pp),skin_count,'self',len(q),flush=True)
  for n,pts in skin_pts.items():
   t=np.array(pts);print('SKINREGION',n,'center',t.mean(0),'bbox',t.min(0),t.max(0),flush=True)
  if len(q):
   ids=np.unique(f[np.unique(q.ravel())].ravel());pts=v[ids];print('SELFCENTER',pts.mean(0),'bbox',pts.min(0),pts.max(0),flush=True)
  if o==cloth:
   rr=np.resize(row,len(v));rmean=rr[f].mean(1);bins=np.floor(rmean[q]/20).astype(int);hist={}
   for i,j in bins:hist[f'{min(i,j)*20}:{max(i,j)*20}']=hist.get(f'{min(i,j)*20}:{max(i,j)*20}',0)+1
   print('SELFROW',hist,flush=True)
