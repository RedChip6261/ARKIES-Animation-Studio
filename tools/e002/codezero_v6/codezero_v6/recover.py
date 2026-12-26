"""Reuse only author-supplied immutable native PNG ranges with a pinned manifest."""
import hashlib,json,zipfile,sys
from pathlib import Path
from PIL import Image,ImageChops
from engine import png,filehash,canonical,digest
def recover(folder):
 folder=Path(folder);data={}
 for k in ('pour','thread','cup'):
  files={};packs={};start,end={'pour':(1,96),'thread':(25,120),'cup':(18,89)}[k]
  stage=Path('plates',k);stage.mkdir(exist_ok=True,parents=True)
  for p in sorted(folder.glob('E002_Recovery_'+k+'_*Native24.zip')):
   with zipfile.ZipFile(p) as z:
    assert z.testzip() is None
    packs[p.name]=filehash(p)
    for file in z.namelist():
     if not file.endswith('.png'):continue
     assert Path(file).name==file and file not in files
     q=stage/file;q.write_bytes(z.read(file));assert png(q,[180,320])
     files[file]=filehash(q)
  assert sorted(files)==[f'{i:04d}.png' for i in range(start,end+1)]
  data[k]=dict(packs=packs,png=files,range=[start,end],source=json.load(open('evidence/continuity/contact_summary.json'))['original_source'][k.capitalize()])
  if k!='cup':
   reference='build/calibration/0048.png' if k=='pour' else 'frames/probe/0082.png'
   a=Image.open(reference).convert('RGB');b=Image.open(stage/Path(reference).name).convert('RGB')
   assert ImageChops.difference(a,b).getbbox() is None
   data[k].update(calibration=Path(reference).name,rmse=0)
  print(k,len(files))
 Path('evidence/archive.json').write_text(json.dumps(data,indent=2))
def adopt(spec):
 from arkies import compile_shots
 data=json.loads(Path('evidence/archive.json').read_text())
 for name,t in compile_shots(spec)['tasks'].items():
  if name not in ['thread','pour_pre','pour_post','pour']:continue
  k=name.split('_')[0];d=data[k]
  cfg=json.loads(Path('cfg',k+'.json').read_text())
  assert filehash(cfg['source'])==d['source'] and d['rmse']==0 and not t.get('unresolved')
  info=json.loads(Path('cfg',k+'_assets.json').read_text())
  assert info['hash']==d['source'] and info['seed']==cfg['seed']==0 and info['fps']==24 and cfg['size']==[180,320] and cfg['samples']==4
  assert not set(cfg).difference({'id','source','entry','seed','blender','size','samples','threads'}) and not t['deps']
  raw={p:filehash(p) for p in t['inputs']}
  env={e:__import__('os').environ.get(e) for e in t.get('env_keys',[])}
  assert not any(env.values())
  key=digest(canonical([6,t,raw,{},env,t['identity']]))
  dest=Path('.codezero-v6',digest(name.encode())[:12]+'-'+key)
  dest.mkdir(exist_ok=True)
  for f in t['frames']:
   file=f'{f:04d}.png';src=Path('plates',k,file);q=dest/file
   assert filehash(src)==d['png'][file] and png(src,t['size'])
   q.write_bytes(src.read_bytes());q.with_suffix('.ok').write_text(json.dumps(dict(sha256=d['png'][file],archive=True,frame=f)))
  print('verified archive range',name,len(t['frames']))
if __name__=='__main__':
 if sys.argv[1]=='--adopt':adopt(json.loads(Path('shot_spec.json').read_text()))
 else:recover(sys.argv[1])
