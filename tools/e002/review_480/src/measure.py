"""Run an isolated Code_Zero pass and measure process-tree usage via wait4."""
import json,sys,os,hashlib,time,subprocess
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
def execute(tag,target='encode',spec='episode_spec.json',cold=False):
 argv=[sys.executable,'../studio/codezero_v6/arkies.py',spec,'--target',target,'--workers','2']
 if cold:argv+=['--cold']
 fn=Path('qa/'+tag+'.json')
 with fn.open('wb') as log:
  start=time.perf_counter()
  p=subprocess.Popen(argv,stdout=log)
  _,exitcode,r=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(exitcode)
  assert not p.returncode,p.returncode
  wall=time.perf_counter()-start
 a=json.loads(fn.read_text())
 data=dict(wall=wall,user=r.ru_utime,system=r.ru_stime,cpu=r.ru_utime+r.ru_stime,rss_KiB=r.ru_maxrss,minor_faults=r.ru_minflt,major_faults=r.ru_majflt,input_blocks=r.ru_inblock,output_blocks=r.ru_oublock,voluntary_switches=r.ru_nvcsw,involuntary_switches=r.ru_nivcsw,hits=a['hits'],executed=a['executed'],hash_reads=a['hash_reads'],rendered=sum(v.get('rendered',0) for v in a['tasks'].values()),reused=sum(v.get('reused',0) for v in a['tasks'].values()))
 if target=='encode':
  data['sha256']=hashlib.sha256(Path('build/E002_480p_Review.mp4').read_bytes()).hexdigest()
 Path('qa/'+tag+'_resources.json').write_text(json.dumps(data,indent=1))
 print(tag,'wall',round(wall,2),'executed',a['executed'],'hits',a['hits'],flush=True)
 return data
if __name__=='__main__':
 first=execute('assembly');next_run=execute('repeat')
 assert first['sha256']==next_run['sha256'] and not next_run['executed']
