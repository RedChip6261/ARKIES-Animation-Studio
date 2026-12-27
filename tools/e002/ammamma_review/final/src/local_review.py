"""Standalone recovery when the studio checkout is not present. Linux or macOS."""
import hashlib, json, os, subprocess,sys
from pathlib import Path
from movie import blocks, encode
def sha(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def valid(img, f, fp):
 try:
  s=json.loads(img.with_suffix('.ok').read_text())
  return s['frame']==f and fp==s.get('source') and s['sha256']==sha(img)
 except (OSError,ValueError,KeyError):
  return False
def main():
 if Path('frames').exists():assert not any(x.is_symlink()for x in Path('frames').iterdir()),'Use a fresh directory for standalone rendering. V6 owns the existing symlinks.'
 global_id=''.join(sha(Path(k))for k in ['work/raster.so','src/form.py','src/render.py','work/actor.npz','work/acting.json'])
 for a,b in blocks:
  out=Path('frames',str(a))
  out.mkdir(parents=True,exist_ok=True)
  needed={}
  for f in range(a,b+1):
   src=Path('work/eval',f'{f:04}.bin')
   state=json.loads(src.with_suffix('.json').read_text())
   assert state['sha256']==sha(src) and state['frame']==f
   tag=hashlib.sha256((global_id+state['sha256']).encode()).hexdigest()
   if not valid(out/f'{f:04}.png',f,tag):needed[f]=tag
  if needed:
   subprocess.run([sys.executable,'src/render.py',str(out),','.join(map(str,needed))],check=True)
   for f,tag in needed.items():
    p=out/f'{f:04}.ok';receipt=json.loads(p.read_text());receipt['source']=tag
    tmp=p.with_suffix('.new');tmp.write_text(json.dumps(receipt));os.replace(tmp,p)
  print(a,b,len(needed),'frames rebuilt',flush=True)
 path=Path('art/Ammamma_Motion.mp4')
 if not path.exists():encode(str(path))
 else:
  alt=path.with_name('Ammamma_Rerender.mp4')
  assert not alt.exists(),'Archive previous edits before encoding again'
  encode(str(alt))
if __name__=='__main__':main()
