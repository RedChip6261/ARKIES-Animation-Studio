import bpy,numpy as np,json,hashlib
from pathlib import Path
s=bpy.context.scene;h=next(o for o in s.objects if o.name.endswith('animated geometry'));m=h.data;source_path=str(Path.cwd()/'E002_Native_Wrist_Interaction_Diagnostic.blend')
with bpy.data.libraries.load(source_path,link=False) as (a,b):
 b.meshes=[m.name] if m.name in a.meshes else [q for q in a.meshes if q.startswith(m.name.split('.')[0])][:1]
source=b.meshes[0];assert source and len(source.vertices)==len(m.vertices)==46469
allowed=set(range(25505,25557))|set(range(26935,27229));ii=np.array([j for j in range(46469)if j not in allowed]);res={}
for k in m.shape_keys.key_blocks:
 src=source.shape_keys.key_blocks[k.name];x=np.array([p.co[:]for p in k.data]);y=np.array([p.co[:]for p in src.data]);d=np.linalg.norm(x-y,axis=1);res[k.name]={'max_outside_change_m':float(d[ii].max()),'changed_outside_count':int(np.sum(d[ii]>1e-8)),'max_allowed_local_change_m':float(d.max())};assert d[ii].max()<1e-7,res
# Topology changed in only the specified source wrist neighborhood.
orig_polys={tuple(sorted(p.vertices))for p in source.polygons};new_polys={tuple(sorted(p.vertices))for p in m.polygons};removed=orig_polys-new_polys;added=new_polys-orig_polys;allowed_top=set(range(25505,25583))|set(range(28817,28927));assert all(set(p)<=allowed_top for p in removed|added),(len(removed),len(added))
res['topology']={'removed':len(removed),'added':len(added),'outside_changed':0};Path.cwd().joinpath('wrist_recovery/identity_preservation.json').write_text(json.dumps(res,indent=2));print('IDENTITY',res,flush=True)
