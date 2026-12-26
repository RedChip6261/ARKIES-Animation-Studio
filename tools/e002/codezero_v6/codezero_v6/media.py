"""E002 review-only mix, Telugu captions and assembly. No time stretch."""
import json,wave,sys,subprocess,tempfile,hashlib
from pathlib import Path
def read(p):
 with wave.open(str(p)) as f:
  assert f.getparams()[:3]==(1,2,48000);return f.readframes(f.getnframes())
def mix(out):
 c=json.loads(Path('cfg/timing.json').read_text())
 assert len(c['onsets'])==2 and c['sample_rate']==48000
 a=bytearray(960000*2);prev=0
 for i,on in enumerate(c['onsets'],1):
  clip=read('source/E002_D0%d.wav'%i);end=on+len(clip)//2
  assert prev<=on<end<=432000
  a[on*2:end*2]=clip;prev=end
 with wave.open(out,'wb') as f:
  f.setparams((1,2,48000,0,'NONE',''));f.writeframes(a)
 assert read(out)==a and not any(a[864000:])
def stamp(x):
 s,ms=divmod((x+24)//48,1000);return f'00:{s//60:02}:{s%60:02},{ms:03}'
def captions(out):
 c=json.loads(Path('cfg/timing.json').read_text())
 lines=json.loads(Path('cfg/telugu.json').read_text())
 assert len(lines)==len(c['onsets'])==2
 with open(out,'w') as f:
  for i,(on,line) in enumerate(zip(c['onsets'],lines),1):
   end=on+len(read('source/E002_D0%d.wav'%i))//2
   f.write(f'{i}\n{stamp(on)} --> {stamp(end)}\n{line}\n\n')
def check(out):
 j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',out]))
 v,a=j['streams'][:2]
 assert [v.get(k) for k in ('codec_name','width','height','nb_frames','r_frame_rate')]==['h264',540,960,'480','24/1']
 assert a['sample_rate']=='48000' and float(a['duration'])==float(v['duration'])==20.0
 subprocess.run(['ffmpeg','-loglevel','error','-xerror','-i',out,'-f','null','-'],check=True)
def encode(out):
 cuts=json.loads(Path('cfg/edit.json').read_text())
 with tempfile.TemporaryDirectory(dir='build') as stage:
  folder=Path(stage);i=0
  for name,a,b in cuts:
   for j in range(a,b+1):
    q=Path('frames',name,f'{j:04d}.png').resolve(strict=True)
    (folder/f'{i:04d}.png').symlink_to(q);i+=1
  assert i==480
  # Presentation scale is independent of the original review render grid.
  style='Fontname=Noto Sans Telugu,Fontsize=12,PrimaryColour=&H00FFFFFF,OutlineColour=&H0013161C,BorderStyle=1,Outline=0.95,Shadow=0.3,MarginV=28,Alignment=2'
  vf="scale=540:960:flags=lanczos,setsar=1,subtitles=build/review.te.srt:fontsdir=cfg/fonts:force_style='"+style+"'"
  subprocess.run(['ffmpeg','-nostdin','-v','warning','-xerror','-framerate','24','-i',str(folder/'%04d.png'),'-i','build/dialogue.wav','-vf',vf,'-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-metadata','title=నల్ల దారం • E002 • V6 excerpt review',out],check=True)
if __name__=='__main__':
 {'mix':mix,'captions':captions,'encode':encode,'check':check}[sys.argv[1]](sys.argv[2])
