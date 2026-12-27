"""Build the approved-Lakshmi edition while preserving the parent cut and its native caches."""
from pathlib import Path as P
import sys,os,json,hashlib,subprocess as sub,time,resource,functools
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONPATH='src')
def sha(p):
 with P(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(P(p).read_text())
def save(p,obj):
 t=json.dumps(obj,ensure_ascii=False,indent=1,sort_keys=True)
 if not P(p).exists() or P(p).read_text()!=t:
  tmp=P(str(p)+'.tmp');tmp.write_text(t);tmp.replace(p)
def ready(n):
 try:
  path=P('geo')/n;d=read(path/'valid.json')
  return not d['changes'] and all((path/f'{i}.bin').stat().st_size==d['size'] for i in d['frames'])
 except (FileNotFoundError,ValueError):return False
@functools.lru_cache(None)
def seal(n):
 path=P('geo')/n;d=read(path/'valid.json')
 assert ready(n)
 parent=read('../prod/qa/native.json')[n];assert parent['sha256']==d['source']
 deps=[path/k for k in ('poses.json','top.npz','top.json')]+[P('meta')/(n+'.json')]
 out=P('assets/deps')/(n+'.json')
 save(out,dict(source=d['source'],key=d['key'],meta={str(f):sha(f) for f in deps},samples={f:sha(path/f'{f}.bin')for f in d['frames']}))
 print(n,len(d['frames']),'native samples verified',flush=True)
 return str(out)
def deps(t):
 name=t['id'];k=t['frames'][0]
 if 37<=k<=252:return ['opening']
 if k==1:return ['arrival','opening','portrait']
 return sorted({P(f).parts[1] for f in t['inputs']if f.startswith('geo/')})
def graph(raw,available):
 tasks=[];q=read('build/locked.json')
 for x in raw['shots']:
  if 'frames' not in x or not set(deps(x))<=available:continue
  t=x.copy();t['argv']=[sys.executable,*t['argv'][1:]]
  items=[f for f in x['inputs'] if not f.startswith(('geo/','meta/')) and f!='src/tear.py']
  items+=['src/lakshmi.py','assets/native.npz','assets/bind.npz','assets/proof.json','assets/parts.json','assets/actor.npz','assets/ribbon.npy','assets/body.npz','assets/voice.npy','src/paint.cpp']
  if t['id']=='tear':items+=['src/jewel.py','src/third.py']
  t['inputs']=list(dict.fromkeys(items+[seal(n)for n in deps(x)]))
  t['quality']=x['quality']+['600x1068-bicubic','Lakshmi approved']
  assert all(P(i).is_file()for i in t['inputs'])
  tasks.append(t)
 if len(tasks)==55:
  assert [(i['id'],i['frames']) for i in tasks]==[(name,list(range(a,b+1)))for name,a,b in q]
  mux=next(x for x in raw['shots'] if x['id']=='encode').copy()
  mux['inputs']=mux['inputs']+['build/mix.wav','build/te.srt']
  mux['deps']=[t['id']for t in tasks]
  mux['argv']=[sys.executable,*mux['argv'][1:]]
  tasks.append(mux)
 save('cut.json',dict(shots=tasks,renderer_identity='ARKIES native 480x854 24p / Approved Ammamma / 600x1068'))
 return tasks
def measure(label,ids,workers):
 argv=[sys.executable,'../studio/codezero_v6/arkies.py','cut.json','--workers',str(workers)]
 for i in ids:argv.extend(['--target',i])
 path=P('qa')/(label+'.json');start=time.perf_counter()
 with path.open('wb')as out:
  p=sub.Popen(argv,stdout=out)
  _,code,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(code)
  if p.returncode:raise RuntimeError(p.returncode)
 wall=time.perf_counter()-start;results=read(path)
 row=dict(wall=wall,user=u.ru_utime,system=u.ru_stime,cpu=u.ru_utime+u.ru_stime,rss_KiB=u.ru_maxrss,minor_faults=u.ru_minflt,major_faults=u.ru_majflt,input_blocks=u.ru_inblock,output_blocks=u.ru_oublock,voluntary_switches=u.ru_nvcsw,involuntary_switches=u.ru_nivcsw,hits=results['hits'],executed=results['executed'],hash_reads=results['hash_reads'],rendered=sum(x.get('rendered',0)for x in results['tasks'].values()),reused=sum(x.get('reused',0)for x in results['tasks'].values()))
 if 'encode'in ids:row['sha256']=sha('build/E002_480p_Review.mp4')
 save('qa/'+label+'_resources.json',row)
 print(label,round(wall,1),'sec',row['executed'],'built',row['hits'],'hits',flush=True)
 return row
def main():
 raw=read('review_spec.json');source={n for t in raw['shots'] if 'frames'in t for n in deps(t)}
 P('assets/deps').mkdir(parents=True,exist_ok=True)
 available=set();done=set();jobs=[];i=0
 while True:
  available.update(n for n in source-available if ready(n))
  ids=[t['id'] for t in raw['shots']if 'frames'in t and set(deps(t))<=available and t['id']not in done]
  if not ids:
   if '--wait'not in sys.argv:raise ValueError('Missing poses '+str(source-available))
   time.sleep(6);continue
  tasks=graph(raw,available);i+=1
  if len(tasks)==56:break
  print('wave',i,ids,flush=True)
  jobs.append(measure(f'wave{i}',ids,min(len(ids),3)))
  done.update(ids)
 jobs.append(measure('assembly',['encode'],6))
 totals={k:(max if k=='rss_KiB'else sum)(r[k]for r in jobs) for k in jobs[0]if k!='sha256'}
 totals['sha256']=jobs[-1]['sha256']
 save('qa/render_resources.json',totals)
 repeat=measure('repeat',['encode'],6)
 assert totals['sha256']==repeat['sha256'] and not repeat['executed']
if __name__=='__main__':main()
