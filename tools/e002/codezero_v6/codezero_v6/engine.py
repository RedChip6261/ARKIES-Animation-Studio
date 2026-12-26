"""Trusted local DAG. One atomic file or versioned image sequence per node."""
import hashlib,json,os,subprocess,sqlite3,time,shutil,uuid,fcntl
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from adaptive import plan
import psutil
from PIL import Image
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()
def filehash(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def png(p,size):
 try:
  with Image.open(p) as im:
   if im.format!='PNG' or list(im.size)!=size:return False
   im.verify()
  with Image.open(p) as im:im.load()
  return p.read_bytes().endswith(b'IEND\xaeB\x60\x82')
 except (OSError,ValueError,SyntaxError):return False

def invoke(argv,cwd,timeout,log):
 peak=0;start=time.monotonic()
 with open(log,'wb') as file:
  with subprocess.Popen(argv,cwd=cwd,stdout=file,stderr=subprocess.STDOUT) as job:
   try:
    proc=psutil.Process(job.pid)
    while job.poll() is None:
     try:peak=max(peak,proc.memory_info().rss)
     except psutil.NoSuchProcess:pass
     if time.monotonic()-start>timeout:raise TimeoutError(log)
     try:job.wait(timeout=.1)
     except subprocess.TimeoutExpired:continue
   except BaseException:
    if job.poll() is None:job.kill()
    raise
   if job.returncode:raise RuntimeError(f'{log}: '+log.read_text(errors='replace')[-700:])
 return peak

def run(manifest,root,cold=False,targets=None,workers=1):
 root=Path(root).resolve();nodes=manifest['tasks'];start=time.perf_counter()
 store=root/'.codezero-v6';store.mkdir(exist_ok=True)
 locked=open(store/'job.lock','a');fcntl.flock(locked,fcntl.LOCK_EX|fcntl.LOCK_NB)
 db=sqlite3.connect(store/'cache.sqlite')
 db.execute('create table if not exists cache(id text primary key, fingerprint text, hashes text, seconds real)')
 stats={'executed':0,'hits':0,'hash_reads':0,'tasks':{}}
 memo={};owners={};done={};wanted=set();unsafe=set()
 def local(p):
  q=root/p;q.parent.resolve().relative_to(root);q.resolve().relative_to(root)
  if q.name in ('','.','..') or '..' in q.parts or q.relative_to(root).parts[0].startswith('.codezero'):raise ValueError(p)
  return q
 def hash1(q):
  s=q.stat();k=(q,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_ino)
  if k not in memo:memo[k]=filehash(q);stats['hash_reads']+=1
  return memo[k]
 for n,t in nodes.items():
  if len(t['outputs'])!=1:raise ValueError('publish one atomic file or one frame directory per task')
  q=local(t['outputs'][0])
  if q in owners:raise ValueError('duplicate output')
  owners[q]=n
 def ancestors(n):
  a=set();stack=list(nodes[n].get('deps',[]))
  while stack:
   d=stack.pop()
   if d not in a:a.add(d);stack.extend(nodes[d].get('deps',[]))
  return a
 order=plan(nodes,dict(db.execute('select id,max(seconds,0.001) from cache')))
 for n,t in nodes.items():
  a=ancestors(n)
  for p in t['inputs']:
   q=local(p)
   if q in owners and owners[q] not in a:raise ValueError('undeclared producer '+p)
 for n in targets if targets is not None else nodes:wanted.update(ancestors(n)|{n})
 def inputs(t):return {p:hash1(local(p)) for p in t['inputs'] if local(p) not in owners}
 def expected(t):return [f'{i:04d}.png' for i in t['frames']] if t.get('frames') else ['file']
 def intact(dst,t,old):
  try:
   names=expected(t)
   return len(names)==len(old) and all((dst/p if p!='file' else dst).is_file() and old.get(p)==hash1(dst/p if p!='file' else dst) for p in names)
  except OSError:return False
 def produce(n,t,key,old,prior):
  began=time.perf_counter();uid=digest(n.encode())[:12];dst=local(t['outputs'][0]);dst.parent.mkdir(parents=True,exist_ok=True)
  work=store/(uid+'-'+key)
  log=store/(uid+'.log');peak=0;reused=0;rendered=0
  if t.get('frames'):
   if cold or n in unsafe:work=store/(uid+'-'+uuid.uuid4().hex)
   work.mkdir(exist_ok=True)
   needed=[];out={}
   def valid(p,h):return h and p.is_file() and h==filehash(p) and png(p,t['size'])
   for i in t['frames']:
    name=f'{i:04d}.png';q=work/name;ok=q.with_suffix('.ok')
    try:entry=json.loads(ok.read_text())['sha256']
    except (OSError,ValueError,KeyError):entry=None
    if not cold and n not in unsafe:
     if valid(q,entry):reused+=1;continue
     if old and valid(dst/name,old.get(name)):
      shutil.copyfile(dst/name,q);ok.write_text(json.dumps({'sha256':old[name]}));reused+=1;continue
    q.unlink(missing_ok=True);ok.unlink(missing_ok=True);needed.append(i)
   if needed:
    argv=t['argv']+[str(work),','.join(map(str,needed))]
    peak=invoke(argv,root,t.get('timeout',3600),log);rendered=len(needed)
   for name in expected(t):
    q=work/name;h=json.loads(q.with_suffix('.ok').read_text())['sha256']
    if not valid(q,h):raise ValueError('missing/corrupt '+name)
    out[name]=h
   if set(p.name for p in work.glob('*.png'))!=set(out):raise ValueError('unexpected frame')
   if inputs(t)!=prior:raise RuntimeError('input changed during job')
   published=store/(uid+'.ready-'+uuid.uuid4().hex)
   os.replace(work,published)
   tmp=dst.with_name('.'+dst.name+'.link');tmp.unlink(missing_ok=True)
   tmp.symlink_to(os.path.relpath(published,dst.parent));os.replace(tmp,dst)
  else:
   tmp=dst.with_name('.'+dst.stem+'.'+uuid.uuid4().hex+dst.suffix)
   op=t.get('builtin')
   try:
    if op=='sha256':tmp.write_text(filehash(local(t['inputs'][0])))
    elif op in ('copy','concat'):
     with tmp.open('wb') as file:
      for p in t['inputs']:
       with local(p).open('rb') as src:shutil.copyfileobj(src,file)
    elif op is None:
     argv=[str(tmp) if a in ('{out}',str(dst),t['outputs'][0]) else a for a in t['argv']]
     if str(tmp) not in argv:raise ValueError('explicit staging destination required')
     peak=invoke(argv,root,t.get('timeout',300),log)
    else:raise ValueError(op)
    if not tmp.is_file() or not tmp.stat().st_size:raise ValueError('empty output')
    if t.get('verify'):invoke([str(tmp) if a=='{out}' else a for a in t['verify']],root,300,log.with_suffix('.qa'))
    if inputs(t)!=prior:raise RuntimeError('input changed during job')
    out={'file':filehash(tmp)};os.replace(tmp,dst)
   finally:tmp.unlink(missing_ok=True)
  return out,dict(status='executed',seconds=time.perf_counter()-began,peak_rss=peak,rendered=rendered,resumed=reused)
 try:
  with ThreadPoolExecutor(max_workers=workers) as pool:
   while wanted:
    jobs=[]
    for n in order:
     if n not in wanted:continue
     t=nodes[n];deps=t.get('deps',[])
     if not all(d in done for d in deps):continue
     if t.get('unresolved') or unsafe.intersection(deps):unsafe.add(n)
     data=inputs(t);env={k:os.environ.get(k) for k in t.get('env_keys',[])}
     key=digest(canonical([6,t,data,{d:done[d] for d in deps},env,t.get('identity',manifest.get('environment'))]))
     row=db.execute('select fingerprint,hashes from cache where id=?',(n,)).fetchone()
     try:old=json.loads(row[1]) if row and row[0]==key else {}
     except (ValueError,TypeError):old={}
     if not isinstance(old,dict):old={}
     if not cold and n not in unsafe and intact(local(t['outputs'][0]),t,old):
      done[n]=digest(canonical([key,old]));wanted.remove(n);stats['hits']+=1
      stats['tasks'][n]={'status':'hit','reused':len(t.get('frames',[]))}
     else:jobs.append((n,key,pool.submit(produce,n,t,key,old,data)))
    for n,key,f in jobs:
     output,row=f.result()
     with db:db.execute('insert or replace into cache values(?,?,?,?)',(n,key,json.dumps(output),row['seconds']))
     done[n]=digest(canonical([key,output]));wanted.remove(n);stats['executed']+=1;stats['tasks'][n]=row
  return dict(stats,seconds=time.perf_counter()-start,uncacheable=sorted(unsafe))
 finally:db.close();locked.close()
