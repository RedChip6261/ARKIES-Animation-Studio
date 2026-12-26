"""Encode internal half-cadence motion diagnostic with exact source dialogue. No music added."""
import json,subprocess,hashlib,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import correlate
P=Path(__file__).resolve().parent;frames=P/'motion_frames_12fps';src=P.parent/'Conversation_D01_D02_Original_PCM.wav';out=P/'E002_Anchored_Neck_Motion_Internal_12FPS.mp4';assert len(list(frames.glob('*.png')))==108
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate','12','-pattern_type','glob','-i',str(frames/'*.png'),'-i',str(src),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart','-t','9.000',str(out)],check=True)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]))
v=next(x for x in meta['streams']if x['codec_type']=='video');a=next(x for x in meta['streams']if x['codec_type']=='audio');assert int(v['nb_read_frames'])==108 and abs(float(meta['format']['duration'])-9)<.021
def pcm(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-vn','-f','s16le','-ac','1','-ar','48000','pipe:1']),dtype='<i2').astype(float)
x,y=pcm(src),pcm(out);c=correlate(y,x,mode='full',method='fft');lag=int(np.argmax(c)-(len(x)-1))
if lag>=0:m=min(len(x),len(y)-lag);xx,yy=x[:m],y[lag:lag+m]
else:m=min(len(y),len(x)+lag);xx,yy=x[-lag:-lag+m],y[:m]
r=float(np.corrcoef(xx,yy)[0,1])
# Decode every rendered frame from final encoded video, not directly from original stills.
dec=P/'decoded_motion_12fps';dec.mkdir(exist_ok=True)
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(out),'-vsync','0',str(dec/'%04d.png')],check=True);assert len(list(dec.glob('*.png')))==108
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
for start,end in [(1,36),(37,72),(73,108)]:
 sheet=Image.new('RGB',(6*144,6*274),(246,244,239));d=ImageDraw.Draw(sheet)
 for j,i in enumerate(range(start,end+1)):
  z=Image.open(dec/f'{i:04d}.png');x0=(j%6)*144;y0=(j//6)*274;sheet.paste(z,(x0,y0+18));d.text((x0+2,y0+1),f'{(i-1)/12:05.2f}s / source {i*2-1}',font=font,fill=(35,40,32))
 sheet.save(P/f'Anchored_Dialogue_Decoded_{start:03d}_{end:03d}.png')
qa={'purpose':'internal sampled 12fps proof only; source authored 24fps; not release or approval benchmark','audio_source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'encoded_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'duration_s':float(meta['format']['duration']),'video_frames':int(v['nb_read_frames']),'video_fps':v['avg_frame_rate'],'dimensions':[v['width'],v['height']],'audio_rate':a['sample_rate'],'audio_channels':a['channels'],'audio_source_samples':len(x),'encoded_decoded_audio_samples':len(y),'audio_xcorr_offset_samples':lag,'audio_aligned_correlation':r,'sampled_frame_sequence':list(range(1,217,2))}
(P/'motion_encode_qa.json').write_text(json.dumps(qa,indent=2));print(qa)
