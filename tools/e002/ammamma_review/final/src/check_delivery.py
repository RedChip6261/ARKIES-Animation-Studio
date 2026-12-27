from pathlib import Path
import json,os,subprocess as sp,numpy as np,hashlib,time,sys
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
vid=Path('art/Ammamma_Motion.mp4')
def play():
 st=time.monotonic();q=sp.run(['ffplay','-v','error','-nostats','-autoexit','-threads','3',str(vid)],capture_output=True,env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy'),timeout=45)
 dur=time.monotonic()-st
 assert q.returncode==0 and not q.stderr and 14<dur<32,(q.stderr,dur)
 Path('work/playback.json').write_text(json.dumps(dict(decoder='ffplay SDL headless',elapsed=dur,errors=[],sha256=sha(vid)),indent=1))
def check():
 a=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_entries','packet=pts','-of','json',vid]))
 s=a['streams'][0];ticks=sorted(k['pts']for k in a['packets']);assert ticks==[i*int(s['time_base'].split('/')[-1])//24 for i in range(348)]
 assert s['nb_frames']=='348' and s['width']==1080 and s['height']==1920 and s['avg_frame_rate']=='24/1' and abs(float(s['duration'])-14.5)<1e-6
 q=sp.Popen(['ffmpeg','-xerror','-v','error','-i',vid,'-vf','scale=180:320:flags=area','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
 data=np.frombuffer(q.stdout.read(),'u1').reshape(-1,320,180);assert q.wait()==0 and len(data)==348
 motion=abs(np.diff(data.astype('i2'),axis=0)).mean((1,2));diff=np.where(motion<.001)[0]
 print('decoded frames',len(data),'no movement',len(diff),'max changes',[(int(i+2),float(motion[i])) for i in np.argsort(motion)[-6:]])
 p=sorted(x for d in Path('frames').iterdir() for x in d.glob('*.png'))
 p=sorted(p,key=lambda x:x.name);assert len(p)==348
 hashes=[]
 for f,img in enumerate(p,1):
  sig=json.loads(img.with_suffix('.ok').read_text());h=sha(img);hashes.append(h)
  assert sig['frame']==f and sig['sha256']==h
 meta=json.loads(Path('work/parts.json').read_text())
 report=dict(file=vid.name,sha256=sha(vid),image=[1080,1920],fps=24,seconds=14.5,codec=s['codec_name'],native_source=sha('art/Ammamma.blend'),unique_png=len(set(hashes)),decoded_frames=len(data),near_static_after_180px_decode=[int(i)+2 for i in diff],valid_pts=len(ticks),vertices=sum(x[2] for x in meta['sections']),triangles=sum(x[4]for x in meta['sections']),bones=len(meta['rig']),face_keys=meta['keys'])
 Path('work/verification.json').write_text(json.dumps(report,indent=1));print(str(report)[:390])
 sp.run(['ffmpeg','-v','error','-i',vid,'-vf','select=eq(mod(n\\,15)\\,4),scale=163:290:flags=lanczos,tile=6x4:padding=1','-frames:v','1','-q:v','2','-y','work/movie_review.jpg'],check=True)
if __name__=='__main__':(play if 'play'in sys.argv else check)()
