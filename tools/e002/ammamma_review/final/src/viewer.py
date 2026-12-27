"""A self-contained Three.js viewer of three evaluated native key poses."""
import json,base64,gzip,hashlib,numpy as np
from pathlib import Path
base=Path('ref/Krishna_ThreeJS/vendor')
def b64(b):return base64.b64encode(b).decode('ascii')
def defl(b):return b64(gzip.compress(b,compresslevel=6,mtime=0))
src=Path('src/viewer.html').read_text()
def write(k,v):
 global src
 src=src.replace('@@'+k+'@@',str(v))
for k in ['core','module']:write(k,defl((base/('three.'+k+'.min.js')).read_bytes()))
write('license',(base/'LICENSE-Three.txt').read_text())
z=np.load('work/actor.npz');tri=z['tri'];t=tri[:,:3];n=len(z['xyz'])
sty=np.zeros(n,'u1')
for i in range(3):sty[t[:,i]]=tri[:,3]
color=np.column_stack([np.rint(z['tint'].clip(0,1)*255).astype('u1'),sty])
index=np.diff(t.astype('i4').flatten(),prepend=np.int32(0)).astype('<i4')
write('n',n);write('nt',len(t))
pos=[]
for j in [2,51,307]:
 p=np.fromfile(f'work/eval/{j:04d}.bin','f').reshape(-1,3)
 q=np.rint((p-[0,0,.788])*38000)
 assert np.max(abs(q))<32767
 pos.append(q.astype('<i2'))
data=index.tobytes()+color.tobytes()+pos[0].tobytes()+(pos[1]-pos[0]).tobytes()+(pos[2]-pos[0]).tobytes()
write('mesh',defl(data))
assert '@@' not in src
Path('art/Ammamma_360.html').write_text(src)
print('page bytes',len(src))
