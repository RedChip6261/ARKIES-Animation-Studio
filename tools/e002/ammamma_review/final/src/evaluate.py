"""Sample Blender's native pose and driver evaluation. Cache keyed by source and evaluation code."""
from pathlib import Path
from mathutils import Vector
import numpy as np, hashlib, bpy, json, os, time, sys
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
scene=bpy.context.scene;meta=json.load(open('work/parts.json'));seq=json.load(open('work/acting.json'))
m=meta['sections'];nv=sum(q[2]for q in m)
assert len(bpy.data.objects['Lakshmi • 51 controls'].pose.bones)==51
folder=Path('work/eval');folder.mkdir(parents=True,exist_ok=True)
fingerprint=[sha(p)for p in [__file__,bpy.data.filepath,'work/parts.json','work/acting.json']]
pts=np.empty((nv,3),'f');tm=time.monotonic();count=0
fargs=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
for f in (list(map(int,fargs)) if fargs else range(1,len(seq)+1)):
 path=folder/f'{f:04}.bin';receipt=path.with_suffix('.json')
 if path.is_file() and receipt.is_file():
  d=json.loads(receipt.read_text())
  if d['sources']==fingerprint and d['sha256']==sha(path):continue
 scene.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 for name,a,n,off,nf,b in m:
  o=bpy.data.objects[name].evaluated_get(g);assert len(o.data.vertices)==n
  o.data.vertices.foreach_get('co',pts[a:a+n].ravel())
 assert np.isfinite(pts).all()
 c=scene.camera.evaluated_get(g);expect=seq[f-1]['camera'];axis=Vector(expect[3:6])-c.location
 assert (Vector(expect[:3])-c.location).length<.0001 and (axis.normalized()-(c.matrix_world.to_quaternion()@Vector((0,0,-1)))).length<1.e-4
 assert abs(axis.length*36/c.data.lens-expect[6])<.0001
 tmp=path.with_suffix('.part');pts.tofile(tmp);os.replace(tmp,path)
 receipt.write_text(json.dumps(dict(frame=f,sha256=sha(path),sources=fingerprint)))
 count+=1
 if count%50==0 or count==1:print('evaluated',count,round(time.monotonic()-tm,1),flush=True)
print('NATIVE',count,'new',time.monotonic()-tm,flush=True)
