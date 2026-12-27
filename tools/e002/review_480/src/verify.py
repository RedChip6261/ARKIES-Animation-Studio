"""Inspect source receipts and decode the entire export. No expanded frame dump."""
import sys,subprocess,time,numpy as np,json,wave,hashlib,csv,os
from pathlib import Path
from PIL import Image
from collections import Counter
import scipy.signal as sig
vid=Path('build/E002_480p_Review.mp4');shots=json.load(open('build/locked.json'));qa=Path('qa')
def readfile(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def source():
 table=[];previous='';hrs=[];h=hashlib.sha256()
 for name,b,e in shots:
  d=Path('frames')/name
  assert len(list(d.glob('*.png')))==e-b+1
  for i in range(b,e+1):
   png=d/f'{i:04d}.png'
   row=json.load(open(png.with_suffix('.ok')));v=readfile(png)
   assert row['sha256']==v and row['frame']==i and i==len(table)+1
   if previous==v:hrs.append(i)
   previous=v;h.update(bytes.fromhex(v));table.append([i,name,v,round(row['duration'],6)])
 with open(qa/'frames.csv','w')as g:
  w=csv.writer(g);w.writerow(['frame','shot','sha256','render_wall_s']);w.writerows(table)
 assert len(table)==3600
 out={'shots':len(shots),'count':len(table),'sequence_sha256':h.hexdigest(),'unique_png':len(set(x[2]for x in table)),'repeat_from_previous':hrs}
 (qa/'source.json').write_text(json.dumps(out,indent=1));print('source',str(out)[:360],flush=True)
def run(args):return subprocess.check_output(args)
def audio():
 with wave.open('build/mix.wav')as w:x=np.frombuffer(w.readframes(7200000),'<i2').astype(float)/32768
 y=np.frombuffer(run(['ffmpeg','-v','error','-xerror','-i',str(vid),'-map','0:a','-f','f32le','-']),'<f4').astype(float)
 with wave.open('build/dry.wav')as w:dry=np.frombuffer(w.readframes(7200000),'<i2').astype(float)/32768
 assert not dry[939200:1148800].any()
 out=[]
 for q in json.load(open(qa/'voices.json')):
  a,b=q['start'],q['end'];r=dry[a:b];z=y[a:b]
  corr=sig.correlate(z,r,'full',method='fft');lag=np.argmax(corr)-len(r)+1
  out.append(dict(cue=q['cue'],lag_samples=int(lag),dry_correlation=round(float(np.corrcoef(r,z)[0,1]),6),mix_correlation=round(float(np.corrcoef(x[a:b],z)[0,1]),6)))
 evidence=dict(cues=out,silent_D03_dry=True,decoded_len=len(y),peak_dBFS=round(float(20*np.log10(abs(y).max())),3),clipped=int((abs(y)>=1.).sum()),min_corr=min(t['dry_correlation']for t in out))
 (qa/'audio.json').write_text(json.dumps(evidence,indent=1));print('audio',str(evidence)[-180:],'lags',set(t['lag_samples'] for t in out),flush=True)
def picture():
 fmt=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(vid)]))
 (qa/'probe.json').write_text(json.dumps(fmt,indent=1))
 v,a=fmt['streams'];assert v['codec_name']=='h264' and a['codec_name']=='aac' and v['nb_frames']=='3600' and v['width']==480 and v['height']==854 and v['r_frame_rate']=='24/1' and v['avg_frame_rate']=='24/1'
 assert float(v['duration'])==float(a['duration'])==150 and a['sample_rate']=='48000'
 ticks=np.fromstring(run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','csv=p=0',str(vid)]).decode(),sep='\n',dtype=np.int64)
 assert np.array_equal(np.sort(ticks),np.arange(3600)*int(v['time_base'].split('/')[-1])//24)
 # Hash native decoded luma. Measure motion at a fixed 120x213 scale with no B-frame reorder.
 p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','4','-i',str(vid),'-an','-vf','extractplanes=y','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
 motion=[];prev=None;same=[];last=None;cuts={b for name,b,e in shots};n=0;hrs=0;longest=0
 for f in range(1,3601):
  v=p.stdout.read(480*854);assert len(v)==480*854
  if last==v:same.append(f);hrs+=1;longest=max(longest,hrs)
  else:hrs=0
  u=np.frombuffer(v,'u1').reshape(854,480)[1:853:4,::4].astype('i2')
  d=abs(u-prev) if prev is not None else u*0
  motion.append([f,int(f in cuts),round(float(u.mean()),4),round(float(u.std()),4),round(float(d.mean()),5),int((d>10).sum())])
  prev=u;last=v;n+=1
 assert p.stdout.read()==b'' and p.wait()==0
 with open(qa/'motion.csv','w')as g:
  w=csv.writer(g);w.writerow(['frame','cut','Y_mean','Y_std','Y_mad','sample_pixels_over_10']);w.writerows(motion)
 out={'sha256':readfile(vid),'bytes':vid.stat().st_size,'decoded_video_frames':n,'unique_pts':len(set(ticks)),'same_luma_as_prior':same,'longest_repeated_run':longest,'min_luma_sd':min(x[3]for x in motion),'largest_in_shot_changes':sorted((x for x in motion if not x[1]),key=lambda x:-x[4])[:14]}
 (qa/'movie.json').write_text(json.dumps(out,indent=1));print('motion',str(out)[:510],flush=True)
def play():
 t=time.perf_counter();r=subprocess.run(['ffplay','-autoexit','-loglevel','error','-nostats','-threads','2',str(vid)],env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy'),timeout=200,capture_output=True)
 e=time.perf_counter()-t
 result=dict(player='FFplay • SDL dummy audio and video',elapsed=e,sha256=readfile(vid),exitcode=r.returncode,errors=r.stderr.decode())
 (qa/'playback.json').write_text(json.dumps(result,indent=1));print(result)
 assert r.returncode==0 and not r.stderr and 149.5<e<174
if __name__=='__main__':
 for s in sys.argv[1:]:{'source':source,'picture':picture,'audio':audio,'play':play}[s]()
