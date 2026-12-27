"""Paired original vs V6 trials. Run in isolation from the production renderer."""
from pathlib import Path
import subprocess,json,hashlib,os,sys,shutil,time,statistics,psutil,resource,tempfile
from PIL import Image
def dump(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False))
def frame_task(name,f):
 return dict(id=name,inputs=['source/opening.blend','codezero_v6/bench_render.py','codezero_v6/render_native_opening_or_cup.py',name+'.json','rig.json','timing.json'],frames=[f],size=[180,320],threads=8,quality=[180,320,4,0],outputs=['frames/'+name],argv=['blender','--factory-startup','--background','--disable-autoexec','source/opening.blend','-t','8','--python-exit-code','1','-P','codezero_v6/bench_render.py','--',name+'.json'])
def layer(name,out,inputs,deps=[]):
 return dict(id=name,inputs=['codezero_v6/bench_media.py',*inputs],outputs=[out],deps=deps,argv=[sys.executable,'codezero_v6/bench_media.py',name,'{out}'])
jobs=[frame_task('ask',94),frame_task('reply',150),layer('audio','audio.wav',['source/Conversation_D01_D02_Original_PCM.wav','timing.json']),layer('caption','caption.srt',['caption.json','timing.json']),layer('mux','result.mp4',[],['ask','reply','audio','caption'])]
scenarios=['clean','unchanged','one_shot','shared_rig','caption_only']
def baseline(which):
 # Invalidate the minimum stale PNGs by hand, as the original filename guard cannot
 # detect pose or camera edits. Run the original guard on every requested frame.
 hits=0
 for t in jobs:
  output=Path(t['outputs'][0])
  if t.get('frames'):
   f=t['frames'][0];p=output/f'{f:04d}.png'
   if which=='shared_rig' or (which=='one_shot' and t['id']=='ask'):
    if p.exists():p.replace(p.with_suffix('.prev'))
   hits+=int(p.exists())
   subprocess.run(t['argv']+[str(output),str(f)],stdout=subprocess.DEVNULL,check=True)
  else:subprocess.run(t['argv'][:-1]+[str(output)],check=True)
 print(json.dumps(dict(executed=5-hits,hits=hits)))
def prepare(root,mode):
 root.mkdir(parents=True);(root/'source').mkdir();(root/'codezero_v6').mkdir()
 for f in ['source/opening.blend','source/Conversation_D01_D02_Original_PCM.wav',*Path('codezero_v6').glob('*.py')]:shutil.copyfile(f,root/f)
 shutil.copyfile('cfg/telugu.json',root/'caption.json');shutil.copyfile('cfg/timing.json',root/'timing.json')
 dump(root/'rig.json',{'scale':1})
 for k in ['ask','reply']:dump(root/(k+'.json'),dict(shift=0,receipt=mode=='v6'))
 dump(root/'trial.json',dict(renderer_identity='E002 Blender 4.3.2 CPU 4spp fixed seed 0 8t',shots=jobs))
def update(root,which):
 if which=='one_shot':
  p=root/'ask.json';x=json.loads(p.read_text());x['shift']=.018;dump(p,x)
 if which=='shared_rig':dump(root/'rig.json',{'scale':1.015})
 if which=='caption_only':
  p=root/'caption.json';d=json.loads(p.read_text());d[0]=d[0].rstrip('.')+'…';dump(p,d)
def measure(root,mode,which):
 argv=[sys.executable,'codezero_v6/compare.py','original',which] if mode=='original' else [sys.executable,'codezero_v6/arkies.py','trial.json','--workers','1']
 return instrument(argv,root,mode,'result.mp4',2)
def instrument(argv,root,mode,output,nframes):
 r=resource.getrusage;before=r(resource.RUSAGE_CHILDREN)
 started=time.perf_counter();peak=0;samples=0
 with subprocess.Popen(argv,cwd=root,stdout=subprocess.PIPE,text=True) as proc:
  top=psutil.Process(proc.pid)
  while proc.poll() is None:
   try:
    rss=0
    for p in [top]+top.children(recursive=True):
     try:rss+=p.memory_info().rss
     except psutil.NoSuchProcess:pass
    peak=max(peak,rss);samples+=1
   except psutil.NoSuchProcess:pass
   time.sleep(.025)
  elapsed=time.perf_counter()-started
  raw=proc.stdout.read();assert proc.returncode==0,raw
 after=r(resource.RUSAGE_CHILDREN)
 user=after.ru_utime-before.ru_utime;sy=after.ru_stime-before.ru_stime
 stats=json.loads(raw)
 out=dict(wall_s=elapsed,user_s=user,system_s=sy,cpu_s=user+sy,core_pct=100*(user+sy)/elapsed,peak_mib=peak/1048576,rss_samples=samples,executed=stats['executed'],reused=stats['hits'],blocks_read=after.ru_inblock-before.ru_inblock,blocks_written=after.ru_oublock-before.ru_oublock,minor_faults=after.ru_minflt-before.ru_minflt,major_faults=after.ru_majflt-before.ru_majflt,voluntary_cs=after.ru_nvcsw-before.ru_nvcsw,involuntary_cs=after.ru_nivcsw-before.ru_nivcsw,output_bytes=(root/output).stat().st_size)
 out['rendered']=stats.get('rendered',2-stats['hits']) if mode=='original' else sum(t.get('rendered',0) for t in stats['tasks'].values())
 out['fps']=nframes/elapsed
 return out
def sha(s):return hashlib.sha256(s).hexdigest()
def verify(root):
 def ff(args):return subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(root/'result.mp4'),*args,'pipe:1'])
 video=ff(['-an','-pix_fmt','rgb24','-f','rawvideo']);audio=ff(['-vn','-ac','1','-ar','48000','-f','s16le'])
 assert len(video)==180*320*3*2 and len(audio)>=7900
 timings=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=start_time,duration,nb_frames,sample_rate','-of','json',str(root/'result.mp4')]))
 native=[sha(Image.open(root/'frames'/k/f'{f:04d}.png').convert('RGB').tobytes()) for k,f in [('ask',94),('reply',150)]]
 return dict(video=sha(video),native=native,pcm=sha(audio),samples=len(audio)//2,time=timings['streams'])
def main(count):
 rows=[];results=Path('evidence/trials.json')
 if results.exists():rows=json.loads(results.read_text())
 for i in range(count):
  if sum(r['trial']==i+1 for r in rows)==5:continue
  rows=[r for r in rows if r['trial']!=i+1]
  with tempfile.TemporaryDirectory(dir='build') as tmp:
   roots={k:Path(tmp)/k for k in ['original','v6']}
   for k,p in roots.items():prepare(p,k)
   prev=None
   for idx,which in enumerate(scenarios):
    row={'trial':i+1,'scenario':which}
    for k in (list(roots) if (i+idx)%2==0 else list(roots)[::-1]):
     update(roots[k],which)
     row[k]=measure(roots[k],k,which)
    proof=verify(roots['original']);other=verify(roots['v6'])
    assert proof==other,(which,proof,other)
    if prev:
     diff=[a!=b for a,b in zip(proof['native'],prev['native'])]
     assert diff=={'unchanged':[False,False],'one_shot':[True,False],'shared_rig':[True,True],'caption_only':[False,False]}[which],(which,diff)
     assert proof['pcm']==prev['pcm']
     if which=='caption_only':assert proof['video']!=prev['video']
    prev=proof;row['proof']=proof;rows.append(row);dump(results,rows)
    print(i+1,which,*[round(row[m]['wall_s'],3) for m in roots],flush=True)
if __name__=='__main__':
 if sys.argv[1]=='original':baseline(sys.argv[2])
 else:main(int(sys.argv[1]))
