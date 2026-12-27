"""Export immutable checkpoints and restore verified stills to a matching task only."""
import json,sys,os,zipfile,hashlib,sqlite3,fcntl,tempfile
from engine import digest,canonical,filehash,png
from pathlib import Path
from arkies import compile_shots
def tasks():
 m=compile_shots(json.loads(Path('shot_spec.json').read_text()))
 for n,t in m['tasks'].items():
  if not t.get('frames'):continue
  if t['deps'] or t.get('unresolved'):raise ValueError('Only self-contained source tasks can be restored')
  data={p:filehash(p) for p in t['inputs']};env={k:os.environ.get(k) for k in t.get('env_keys',[])}
  key=digest(canonical([6,t,data,{},env,t.get('identity',m['environment'])]))
  yield n,t,key
def export(path):
 db=sqlite3.connect('.codezero-v6/cache.sqlite');saved={}
 with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_STORED) as z:
  for n,t,key in tasks():
   row=db.execute('select fingerprint,hashes from cache where id=?',(n,)).fetchone()
   assert row and row[0]==key
   rec=json.loads(row[1]);saved[n]={'fingerprint':key,'sha256':rec}
   for f in t['frames']:
    p=Path(t['outputs'][0],f'{f:04d}.png')
    assert filehash(p)==rec[p.name] and png(p,t['size'])
    z.write(p,str(p))
  z.writestr('frames.json',json.dumps(saved,indent=2))
 db.close()
 with zipfile.ZipFile(path) as z:assert z.testzip() is None
 print('verified',sum(len(v['sha256']) for v in saved.values()),'frames',filehash(path))
def restore(path,expected):
 if filehash(path)!=expected:raise ValueError('archive SHA mismatch')
 with zipfile.ZipFile(path) as z:
  data=json.loads(z.read('frames.json'));count=0
  for n,t,key in tasks():
   if n not in data or data[n]['fingerprint']!=key:continue
   work=Path('.codezero-v6',digest(n.encode())[:12]+'-'+key);work.mkdir(exist_ok=True)
   for f in t['frames']:
    name=f'{f:04d}.png';src=t['outputs'][0]+'/'+name;h=data[n]['sha256'][name]
    b=z.read(src)
    if digest(b)!=h:raise ValueError(name)
    q=work/name
    if q.is_file() and filehash(q)!=h:raise ValueError('existing staging conflict '+name)
    tmp=q.with_suffix('.tmp');tmp.write_bytes(b)
    assert png(tmp,t['size']);os.replace(tmp,q);q.with_suffix('.ok').write_text(json.dumps(dict(frame=f,sha256=h,archive=True)))
    count+=1
  print(count,'staged. Invoke arkies.py to revalidate and publish.')
if __name__=='__main__':
 Path('.codezero-v6').mkdir(exist_ok=True)
 with open('.codezero-v6/job.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  {'export':export,'restore':restore}[sys.argv[1]](*sys.argv[2:])
