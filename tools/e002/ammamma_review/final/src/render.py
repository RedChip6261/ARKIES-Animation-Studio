"""C++ raster of the evaluated frames. Per-frame transactions for Code_Zero V6."""
import hashlib,sys,os,time
from form import *
def ready():
 M=Mesh();z=np.load('work/actor.npz');M.t=z['tri'];M.c=z['tint'];M.p=z['xyz']
 return M,json.load(open('work/acting.json'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def frame(M,seq,f,w,H):
 path=Path(f'work/eval/{f:04}.bin');spec=json.loads(path.with_suffix('.json').read_text())
 assert spec['sha256']==sha(path) and spec['frame']==f
 p=np.fromfile(path,'f').reshape(-1,3);assert p.shape==M.p.shape
 cam=np.array(seq[f-1]['camera'],'f')
 data=[p,M.c,M.t,cam];out=np.empty((H,w,3),'u1')
 lib()(w,H,len(p),len(M.t),*[v.ctypes.data for v in data+[out]])
 return Image.fromarray(out)
if __name__=='__main__':
 M,seq=ready();folder=Path(sys.argv[1]);nums=map(int,sys.argv[2].split(','))
 for f in nums:
  t=time.perf_counter();image=frame(M,seq,f,1440,2560)
  im=image.resize((1080,1920),Image.Resampling.LANCZOS)
  if folder.name=='work':
   im.resize((315,560),Image.Resampling.LANCZOS).save(folder/f'native{f:03}.jpg',quality=95)
  else:
   out=folder/f'{f:04d}.png';tmp=out.with_suffix('.tmp')
   im.save(tmp,format='PNG',compress_level=1);os.replace(tmp,out)
   tmp.write_text(json.dumps({'frame':f,'sha256':sha(out)}));os.replace(tmp,out.with_suffix('.ok'))
  if f%20==0 or folder.name=='work':print('render',f,'seconds',round(time.perf_counter()-t,3),flush=True)
