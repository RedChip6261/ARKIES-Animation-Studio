import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from native_krishna import get_components
s=bpy.context.scene;hero=next(o for o in s.objects if o.name.endswith('animated geometry'));r=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'));c=get_components(hero,'01 krishna / arms');v=np.array([q.co[:]for q in hero.data.vertices]);W=np.array(r.data.bones['FarHand'].head_local);D=np.array(r.data.bones['FarHand'].tail_local)-W;D/=np.linalg.norm(D)
print('WRIST',W,'direction',D,flush=True)
for k in [14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32]:
 x=c[k];ix=set(x.tolist());print('COMP',k,x[0],x[-1],len(x),'minmax',v[x].min(0),v[x].max(0),'axial',np.min((v[x]-W)@D),np.max((v[x]-W)@D),'materials',set(p.material_index for p in hero.data.polygons if p.vertices[0] in ix))
 if k in (14,26,27):
  n={14:26,26:22,27:14}[k];rings=x.reshape(-1,n)
  for j,ii in enumerate(rings):
   p=v[ii];mid=p.mean(0);print('RING',k,j,'axial',round(float((mid-W)@D),5),'center',np.round(mid,5),'radius',np.round(np.linalg.norm(p-mid,axis=1).min(),5),np.round(np.linalg.norm(p-mid,axis=1).max(),5),'first',np.round(p[0],5))
