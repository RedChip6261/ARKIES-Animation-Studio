"""Atomic V6 frame worker. The engine supplies the noncontiguous pending frame IDs."""
from pathlib import Path
import sys,json,importlib,time,hashlib,os
import numpy as np
from PIL import Image
def main():
 tag,offset,out,numbers=sys.argv[1:]
 s=importlib.import_module(tag);out=Path(out)
 frames=[int(v) for v in numbers.split(',')];start=time.monotonic()
 for i,k in enumerate(frames):
  t=time.monotonic();m,p,c=s.make(k-int(offset))
  assert np.isfinite(c).all()
  rgb=m.image(p,c)
  assert rgb.shape==(854,480,3) and np.ptp(rgb)>40
  data=Image.fromarray(rgb)
  prefix=out/f'{k:04d}';tmp=prefix.with_suffix('.temp')
  data.save(tmp,format='PNG',compress_level=1)
  dst=prefix.with_suffix('.png');os.replace(tmp,dst)
  proof=dict(frame=k,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),duration=time.monotonic()-t,camera=c.round(5).tolist())
  tmp.write_text(json.dumps(proof));os.replace(tmp,prefix.with_suffix('.ok'))
  if not i%24 or i==len(frames)-1:print(tag,k,i+1,len(frames),round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
