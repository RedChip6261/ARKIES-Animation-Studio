"""Local adaptive routing, bounded retrieval and reversible wire dictionary."""
import json,time,sqlite3,collections,re
from adaptive import AdaptiveContext,pack,unpack
from engine import run
class Runtime:
 def __init__(self,db):
  self.context=AdaptiveContext(db); self.db=self.context.db
  self.db.execute('create table if not exists observations(kind text, strategy text, n integer, total real, primary key(kind,strategy))');self.db.commit()
 def route(self,kind,choices):
  rows={s:(n,t) for s,n,t in self.db.execute('select strategy,n,total from observations where kind=?',(kind,))}
  return min(choices,key=lambda s: rows[s][1]/rows[s][0] if s in rows else -1)
 def observe(self,kind,strategy,seconds):
  with self.db:self.db.execute('insert into observations values(?,?,1,?) on conflict(kind,strategy) do update set n=n+1,total=total+excluded.total',(kind,strategy,seconds))
 def retrieve(self,query,budget=2048):
  return self.context.retrieve(query,min(65536,max(2,budget)))
 def batch(self,queries,budget=2048):
  # Shared budget across unique queries; exact results are cached locally.
  unique=list(dict.fromkeys(queries));out={};remaining=max(0,budget)
  # Reserve JSON keys, spaces and separators before dividing the payload budget.
  while unique and len(json.dumps(dict.fromkeys(unique,[]),ensure_ascii=False).encode())>budget:unique.pop()
  remaining-=len(json.dumps(dict.fromkeys(unique,[]),ensure_ascii=False).encode())-2*len(unique)
  for i,q in enumerate(unique):
   allowance=remaining//(len(unique)-i)
   if allowance<2:break
   value=self.retrieve(q,allowance);out[q]=json.loads(value);remaining-=len(value.encode())
  while out and len(json.dumps(out,ensure_ascii=False).encode())>budget:out.pop(next(reversed(out)))
  return out
 def execute(self,manifest,root,workers=None,cold=False,targets=None):
  import os,psutil,hashlib
  nodes=manifest['tasks']
  renders=[t for t in nodes.values() if t.get("frames")]
  kind="blend:"+hashlib.sha256(json.dumps([manifest.get("environment"),sorted(set(str(t.get("quality")) for t in renders))],sort_keys=True).encode()).hexdigest()[:16]
  cpus=len(os.sched_getaffinity(0));ram=psutil.virtual_memory().available
  threads=max([t.get("threads",1) for t in renders]+[1])
  history=list(self.db.execute('select n,total from observations where kind=?',(kind,)))
  known=self.db.execute("select max(total/n) from observations where kind=?",(kind+":rss",)).fetchone()[0]
  if isinstance(workers,int) and workers<1:raise ValueError("workers must be positive")
  cap=max(1,min(cpus//threads,int(.70*ram/max(known or 0,512*1024**2)),4))
  options=[w for w in (workers or [1,2,4]) if w<=cap] if not isinstance(workers,int) else [workers]
  use=int(self.route(kind,[str(i) for i in options])) if history or isinstance(workers,int) else 1
  result=run(manifest,root,cold=cold,targets=targets,workers=use)
  samples=[r for r in result['tasks'].values() if r.get('rendered',0)>0]
  if samples:
   self.observe(kind,str(use),sum(r['seconds'] for r in samples)/(sum(r['rendered'] for r in samples)*min(use,len(samples))))
   self.observe(kind+":rss",str(use),max(r["peak_rss"] for r in samples))
  return dict(result,workers=use,auto_cap=cap,free_ram=ram,cpus=cpus,learned=bool(samples))
def encode_records(records):
 # Dictionary encoding is for machine transport, not model prompts.
 dictionary=list(dict.fromkeys(records));lookup={v:i for i,v in enumerate(dictionary)}
 return pack(json.dumps([dictionary,[lookup[v] for v in records]],ensure_ascii=False,separators=(',',':')).encode())
def decode_records(packet):
 dictionary,ids=json.loads(unpack(packet));return [dictionary[i] for i in ids]
