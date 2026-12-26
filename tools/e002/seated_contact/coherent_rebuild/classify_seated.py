import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent;src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update();skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];r=bpy.data.objects['Lakshmi armature']
sv,sf,*_=evaluated(skin);sb=bvh(sv,sf)
G=[g.name for g in skin.vertex_groups];owner=[]
for v in skin.data.vertices:
 names={G[g.group]:g.weight for g in v.groups}
 a=sum(w for k,w in names.items()if k.startswith('l-')and any(t in k for t in ('upper_arm','forearm','hand','finger')))
 b=sum(w for k,w in names.items()if k.startswith('r-')and any(t in k for t in ('upper_arm','forearm','hand','finger')))
 lower=sum(w for k,w in names.items()if any(t in k for t in ('thigh','shin','foot','pelvis')))
 owner.append('left arm'if a>.2 and a>b else 'right arm'if b>.2 else 'lower'if lower>.2 else 'torso')
owner=np.array(owner)
print('objects')
for o in s.objects:
 if o.type=='MESH'and ('saree' in o.name.lower()or 'settled' in o.name.lower()or 'fabric' in o.name.lower()):
  print(o.name,len(o.data.vertices),[(m.name,m.type)for m in o.modifiers],flush=True)
def audit_raw(o,idx):
 o.hide_viewport=False;bpy.context.view_layer.update();v,f,*_=evaluated(o,idx)
 if len(v)!=9881:return
 b=bvh(v,f);pairs=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);pairs=pairs[pairs[:,0]<pairs[:,1]]
 a=f[pairs[:,0]];c=f[pairs[:,1]];pairs=pairs[~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))]
 rows=np.mean(f//41,axis=1);rr=rows[pairs];bins=np.floor(rr/20).astype(int);hist={}
 for i,j in bins:hist[f'{min(i,j)*20}-{max(i,j)*20}']=hist.get(f'{min(i,j)*20}-{max(i,j)*20}',0)+1
 skinpairs=np.array(b.overlap(sb),dtype=int).reshape(-1,2);skin_count={}
 for i,j in skinpairs:
  label=owner[sf[j][0]];k=f'{int(rows[i]//20)*20}:{label}';skin_count[k]=skin_count.get(k,0)+1
 print('RAW',o.name,idx,'self',len(pairs),'rowhist',hist,'skin',len(skinpairs),skin_count,'bounds',v.min(0),v.max(0),flush=True)
for o in s.objects:
 if o.type=='MESH'and len(o.data.vertices)==9881 and ('saree' in o.name.lower()or 'settled' in o.name.lower()or 'fabric' in o.name.lower()):
  audit_raw(o,0 if any(m.type=='ARMATURE'for m in o.modifiers)else -1)
raw=bpy.data.objects['Lakshmi continuous woven saree ribbon']
print('TUCK',raw.get('visible_tuck_vertex_indices'),flush=True)
# actual cross-seam faces connecting upper strip (>=157*41) and lower.
q=[]
for f in raw.data.polygons:
 vv=list(f.vertices)
 if min(vv)<157*41 and max(vv)>=157*41:q.append(vv)
print('SHARED SEAM',len(q),q[:3],q[-3:],flush=True)
