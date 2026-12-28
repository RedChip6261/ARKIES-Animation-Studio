"""Trusted deterministic local DAG executor, Python standard library."""
import shutil, argparse, hashlib, json, pathlib, subprocess, sqlite3, time, sys, os
from concurrent.futures import ThreadPoolExecutor

def digest(x): return hashlib.sha256(x).hexdigest()
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def filehash(p):
 with p.open('rb') as f:
  h=hashlib.sha256()
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
  return h.hexdigest()
def run(manifest,root,cold=False,targets=None,workers=2):
 root=pathlib.Path(root).resolve(); nodes=manifest['tasks']; start=time.perf_counter(); stats={'executed':0,'hits':0,'hash_reads':0}; done={}; memo={}; order=[]; active=set(); seen=set(); owners={}
 def path(p):
  q=(root/p).resolve(); q.relative_to(root); return q
 for n,t in nodes.items():
  for p in t['outputs']:
   q=path(p)
   if q in owners: raise ValueError('duplicate output '+p)
   if q.name.startswith('.codezero'): raise ValueError('reserved output')
   owners[q]=n
  for p in t.get('inputs',[]): path(p)
 def visit(n):
  if n in active: raise ValueError('cycle '+n)
  if n in seen:return
  active.add(n)
  for d in nodes[n].get('deps',[]):visit(d)
  active.remove(n);seen.add(n);order.append(n)
 for n in nodes:visit(n)
 for n,t in nodes.items():
  ancestors=set(); pending=list(t.get('deps',[]))
  while pending:
   d=pending.pop()
   if d not in ancestors: ancestors.add(d);pending.extend(nodes[d].get('deps',[]))
  for p in t.get('inputs',[]):
   if path(p) in owners and owners[path(p)] not in ancestors:raise ValueError('undeclared producer '+p)
 seen.clear();order.clear()
 for n in (targets if targets is not None else nodes):visit(n)
 from adaptive import plan
 priority=plan(nodes,manifest.get("durations",{})); rank={n:i for i,n in enumerate(priority)}
 order.sort(key=rank.__getitem__)
 def hashes(paths):
  result={}
  for p in paths:
   q=path(p); s=q.stat(); k=(q,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_ino)
   if k not in memo: memo[k]=filehash(q);stats['hash_reads']+=1
   result[p]=memo[k]
  return result
 version=filehash(pathlib.Path(__file__)); env=digest(canonical([manifest.get('environment',''),sys.version,sorted(os.environ.items())])); db=sqlite3.connect(root/'.codezero-v4.sqlite');db.execute('create table if not exists cache(id text primary key,fingerprint text,outputs text)');db.commit()
 def execute(n):
  t=nodes[n]
  for p in t['outputs']:path(p).unlink(missing_ok=True)
  op=t.get('builtin')
  if op=='sha256':
   path(t['outputs'][0]).write_text(filehash(path(t['inputs'][0])))
  elif op=='copy':
   shutil.copyfile(path(t['inputs'][0]),path(t['outputs'][0]))
  elif op=='concat':
   with path(t['outputs'][0]).open('wb') as out:
    for src in t['inputs']:
     with path(src).open('rb') as inp:shutil.copyfileobj(inp,out)
  elif op is None:subprocess.run(t['argv'],cwd=root,check=True,timeout=t.get('timeout',300),stdout=subprocess.DEVNULL)
  else:raise ValueError('unknown builtin')
 try:
  with ThreadPoolExecutor(max_workers=max(1,workers)) as pool:
   remaining=set(order)
   while remaining:
    ready=[n for n in order if n in remaining and all(d in done for d in nodes[n].get('deps',[]))]; jobs=[]
    for n in ready:
     t=nodes[n]; key=digest(canonical([t,{d:done[d] for d in t.get('deps',[])},hashes(t.get('inputs',[])),env,version])); row=db.execute('select fingerprint,outputs from cache where id=?',(n,)).fetchone(); outputs=t['outputs']
     if not cold and row and row[0]==key and all(path(p).is_file() for p in outputs) and json.loads(row[1])==hashes(outputs):
      stats['hits']+=1;done[n]=digest(canonical(hashes(outputs)));remaining.remove(n)
     else:
      db.execute('delete from cache where id=?',(n,));db.commit();jobs.append((n,key,pool.submit(execute,n)))
    for n,key,f in jobs:
     f.result(); out=hashes(nodes[n]['outputs']);db.execute('insert into cache values(?,?,?)',(n,key,json.dumps(out)));db.commit();done[n]=digest(canonical(out));remaining.remove(n);stats['executed']+=1
 finally:db.close()
 return dict(stats,seconds=time.perf_counter()-start)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('--cold',action='store_true');p.add_argument('--target',action='append');p.add_argument('--workers',type=int,default=2);a=p.parse_args();f=pathlib.Path(a.manifest).resolve();print(json.dumps(run(json.loads(f.read_text()),f.parent,a.cold,a.target,a.workers)))
