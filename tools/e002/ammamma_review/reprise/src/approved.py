import bpy, numpy as np, hashlib, json
from pathlib import Path
source=Path(bpy.data.filepath)
h=hashlib.sha256(source.read_bytes()).hexdigest()
assert h=='73aec46e89420c90d7060e8f76bd67d47686d803126b0dd39520c590614239c3'
meta=json.load(open('assets/parts.json'));z=np.load('assets/actor.npz')
xyz=z['xyz'];pose=xyz.copy();delta=z['shapes'].copy()
errors=[];start,end=meta['face']
for name,first,n,i,nt,joint in meta['sections']:
 o=bpy.data.objects[name];m=o.data
 assert len(m.vertices)==n and len(m.polygons)==nt
 m.vertices.foreach_get('co',pose[first:first+n].ravel())
 if start<=first<end:
  for j,k in enumerate(meta['keys']):
   key=m.shape_keys.key_blocks.get(k)
   if key:
    v=np.empty((n,3),'f');key.data.foreach_get('co',v.ravel())
    section=slice(first-start,first-start+n)
    d=v-pose[first:first+n]
    errors.append(float(abs(delta[j,section]-d).max()))
    delta[j,section]=d
assert max(errors)<2.e-6 and abs(xyz-pose).max()<2.e-6
np.savez('assets/native.npz',xyz=pose,shapes=delta)
Path('assets/proof.json').write_text(json.dumps({'approved':h,'meshes':len(meta['sections']),'native_max_error':max(errors),'keys':meta['keys'],'verts':len(pose)},indent=1))
print('approved',h)
