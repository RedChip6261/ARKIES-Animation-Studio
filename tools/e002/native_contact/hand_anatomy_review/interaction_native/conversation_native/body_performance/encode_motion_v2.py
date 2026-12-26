from pathlib import Path
import subprocess,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;src=P.parent/'Conversation_D01_D02_Original_PCM.wav';o=P/'E002_Ammamma_Gesture_Native24_Mechanics_REVIEW_ONLY.mp4'
frames=sorted((P/'v2_motion_frames').glob('*.png'));assert len(frames)==60 and [int(f.stem)for f in frames]==list(range(49,109))
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-start_number','49','-i',str(P/'v2_motion_frames/%04d.png'),'-i',str(src),'-af','atrim=start_sample=96000:end_sample=216000,asetpts=PTS-STARTPTS','-frames:v','60','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-t','2.5',str(o)],check=True)
def pcm(path):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-f','s16le','-ac','1','-ar','48000','pipe:1']),dtype='<i2').astype(float)
a=pcm(src)[96000:216000];b=pcm(o)[:len(a)]
p=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(o)]));qa={'actual_frames':int(p['streams'][0]['nb_read_frames']),'fps':p['streams'][0]['avg_frame_rate'],'duration':p['format']['duration'],'source_audio_samples':len(a),'decoded_audio_samples_compared':len(b),'zero_lag_correlation':float(np.corrcoef(a[:len(b)],b)[0,1])}
assert qa['actual_frames']==60 and qa['fps']=='24/1'
d=P/'decoded_motion_v2';d.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-v','error','-y','-i',str(o),str(d/'%04d.png')],check=True);F=sorted(d.glob('*.png'));assert len(F)==60
# All decoded frames displayed as a contact sheet: 60 distinct actual files, no temporal interpolation.
for chunk in range(2):
 fs=F[chunk*30:(chunk+1)*30];W=6*120;H=5*232;im=Image.new('RGB',(W,H),'#eee');dd=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10)
 for j,q in enumerate(fs):
  x=(j%6)*120;y=(j//6)*232;im.paste(Image.open(q).convert('RGB').resize((120,213)),(x,y+19));dd.text((x+2,y+3),f'f{49+chunk*30+j} {(chunk*30+j)/24:.2f}s',font=font,fill='black')
 im.save(P/f'Gesture_Native24_Decoded_{chunk+1}.png')
(P/'gesture_native24_encode_qa.json').write_text(json.dumps(qa,indent=2));print(qa)
