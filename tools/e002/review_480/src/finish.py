"""Build the contact-checked review. Captions never introduce an unrecorded line."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile,wave,shutil
def get(k):return json.loads(Path(k).read_text())
def copy_audio(dst):
 with wave.open('build/speech.wav') as f:
  assert f.getparams()[:4]==(1,2,48000,7200000)
  a=f.readframes(7200000)
  assert not any(a[2*939200:2*1148800])
  for q in get('qa/voices.json'):
   assert hashlib.sha256(a[q['start']*2:q['end']*2]).hexdigest()==q['pcm']
 shutil.copyfile('build/speech.wav',dst)
def captions(dst):
 lines=Path('build/E002.te.srt').read_text().strip().split('\n\n')
 assert len(lines)==16
 for c,line in zip(get('qa/voices.json'),lines):
  q=line.splitlines()
  assert 3<=len(q)<=4 and ' '.join(q[2:])==c['line'] and c['cue']!=3
 shutil.copyfile('build/E002.te.srt',dst)
def encode(dst):
 with tempfile.TemporaryDirectory(dir='build') as stage:
  i=0
  for name,a,b in get('build/edit.json'):
   for f in range(a,b+1):
    i+=1;assert i==f
    q=Path('frames',name,f'{f:04d}.png').resolve(strict=True)
    (Path(stage)/q.name).symlink_to(q)
  assert i==3600
  style='Fontname=Noto Sans Telugu,Fontsize=11.2,PrimaryColour=&H00FFFFFF,OutlineColour=&H0013161C,BorderStyle=1,Outline=1.0,Shadow=0.3,MarginV=21,Alignment=2'
  filters="setsar=1,subtitles=build/te.srt:fontsdir=assets/fonts:force_style='"+style+"'"
  cmd=['ffmpeg','-loglevel','error','-nostdin','-threads','4','-framerate','24','-start_number','1','-i',stage+'/%04d.png','-i','build/mix.wav','-vf',filters,'-c:v','libx264','-crf','17','-preset','veryfast','-threads','5','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-metadata:s:a:0','language=tel','-movflags','+faststart','-metadata','title=అదృశ్య అగ్ని • 02 • నల్ల దారం','-metadata','comment=ARKIES • 480p motion review • D03 omitted',dst]
  subprocess.run(cmd,check=True)
  data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',dst]))
  a,b=data['streams'];assert (a['width'],a['height'],a['nb_frames'],a['r_frame_rate'])==(480,854,'3600','24/1') and float(b['duration'])==float(a['duration'])==150.
if __name__=='__main__':{'dialogue':copy_audio,'captions':captions,'encode':encode}[sys.argv[1]](sys.argv[2])
