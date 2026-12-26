import bpy,numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
s.frame_set(72);bpy.context.view_layer.update();center=np.array([-.030133853,-.20927236,1.052572012])
def self_local():
 v,f=mesh(cloth);mask=np.linalg.norm(v[f].mean(1)-center,axis=1)<.12;ff=f[mask];b=bvh(v,ff);p=[(a,c)for a,c in b.overlap(b)if a<c and not set(ff[a])&set(ff[c])];return len(ff),len(p)
mods=list(cloth.modifiers);rows=[]
for i,m in enumerate(mods):
 for j,q in enumerate(mods):q.show_viewport=j<=i
 bpy.context.view_layer.update();v=self_local();rows.append({'stage':m.name,'triangles':v[0],'self_crossings':v[1]});print('STACK',rows[-1],flush=True)
(P/'pallu_stack_local_self_diagnosis.json').write_text(json.dumps(rows,indent=2))
