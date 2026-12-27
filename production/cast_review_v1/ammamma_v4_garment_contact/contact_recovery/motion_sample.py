import os
import bpy,numpy as np,json
from pathlib import Path
P=Path(os.environ['ARKIES_AMMAMMA_STUDIO']).resolve();m=json.load(open(P/'work/parts.json'))['sections'];N=sum(s[2]for s in m);out=Path('contact_recovery/motion_eval');out.mkdir(exist_ok=True)
s=bpy.context.scene
for f in range(245,325):
 s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();p=np.empty((N,3),'f')
 for n,a,l,*_ in m:bpy.data.objects[n].evaluated_get(g).data.vertices.foreach_get('co',p[a:a+l].ravel())
 p.tofile(out/f'{f:04}.bin')
 if f%20==0:print(f,flush=True)
