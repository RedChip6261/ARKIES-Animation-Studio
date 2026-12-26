import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from native_krishna import get_components
s=bpy.context.scene;hero=next(o for o in s.objects if o.name.endswith('animated geometry'));r=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'));c=get_components(hero,'01 krishna / arms');v=np.array([q.co[:]for q in hero.data.vertices]);W=np.array(r.data.bones['FarHand'].head_local);D=np.array(r.data.bones['FarHand'].tail_local)-W;D/=np.linalg.norm(D)
print('WRIST',W,'direction',D,flush=True)

for k in (15,16,17,18,19):
 c0=c[k];n={15:10,16:10,17:14,18:8,19:8}[k];rr=c0.reshape(-1,n);print('YARN',k,[(i,tuple(np.round(v[q].mean(0),5)),round(float(np.linalg.norm(v[q]-v[q].mean(0),axis=1).min()*1000),3),round(float(np.linalg.norm(v[q]-v[q].mean(0),axis=1).max()*1000),3))for i,q in enumerate(rr)],flush=True)
