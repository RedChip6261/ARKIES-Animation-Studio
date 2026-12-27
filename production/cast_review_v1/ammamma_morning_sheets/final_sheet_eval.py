import bpy,numpy as np,json,os
from pathlib import Path
P=Path('/workspace/scratch/06e52428a14f/cast_latest/Ammamma_Studio');meta=json.load(open(P/'work/parts.json'));sections=meta['sections']
out=Path('final_sheet_eval');tag=os.environ['ARKIES_SHEET_TAG'];s=bpy.context.scene
for f in [136,228,282,307]:
 s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();arrays=[]
 for n,a,l,*_ in sections:
  o=bpy.data.objects[n].evaluated_get(g);p=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',p.ravel());arrays.append(p)
 body=arrays[0];rest=np.vstack(arrays[1:]);np.savez(out/f'{tag}_{f:04}.npz',body=body,rest=rest)
 print(tag,f,len(body),len(rest),flush=True)
