import json,subprocess,hashlib,wave,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import correlate
P=Path(__file__).resolve().parent;frames=P/'coherent_excerpt_frames';src=P.parent/'Conversation_D01_D02_Original_PCM.wav';wav=P/'E002_Coherent_Exact_Excerpt_PCM.wav';out=P/'E002_Coherent_Dialogue_Excerpt_Native24_REVIEW_ONLY.mp4'
assert sorted(p.name for p in frames.glob('*.png'))==[f'{f:04d}.png'for f in range(88,217)]
with wave.open(str(src),'rb') as r:
 assert r.getframerate()==48000 and r.getnchannels()==1 and r.getsampwidth()==2
 r.setpos(174000);pcm=r.readframes(258000);assert len(pcm)==516000
with wave.open(str(wav),'wb') as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(pcm)
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate','24','-pattern_type','glob','-i',str(frames/'*.png'),'-i',str(wav),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart','-t','5.375',str(out)],check=True)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]));v=next(x for x in meta['streams']if x['codec_type']=='video');a=next(x for x in meta['streams']if x['codec_type']=='audio');assert int(v['nb_read_frames'])==129 and v['avg_frame_rate']=='24/1' and abs(float(meta['format']['duration'])-5.375)<.022
def readpcm(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-vn','-f','s16le','-ac','1','-ar','48000','pipe:1']),dtype='<i2').astype(float)
x,y=readpcm(wav),readpcm(out);lag=int(np.argmax(correlate(y,x,mode='full',method='fft'))-(len(x)-1))
if lag>=0:m=min(len(x),len(y)-lag);xx,yy=x[:m],y[lag:lag+m]
else:m=min(len(x)+lag,len(y));xx,yy=x[-lag:-lag+m],y[:m]
r=float(np.corrcoef(xx,yy)[0,1])
dec=P/'coherent_decoded_frames';dec.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(out),'-vsync','0',str(dec/'%04d.png')],check=True);assert len(list(dec.glob('*.png')))==129
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
for start,end in [(1,32),(33,64),(65,96),(97,129)]:
 n=end-start+1;cols=6;rows=(n+cols-1)//cols;sheet=Image.new('RGB',(cols*180,rows*338),(246,244,239));d=ImageDraw.Draw(sheet)
 for j,i in enumerate(range(start,end+1)):
  z=Image.open(dec/f'{i:04d}.png');x0=(j%cols)*180;y0=(j//cols)*338;sheet.paste(z,(x0,y0+18));d.text((x0+2,y0+1),f'{(i-1)/24:05.2f}s / frame {i+87}',font=font,fill=(35,40,32))
 sheet.save(P/f'Coherent_Native24_Decoded_{start:03d}_{end:03d}.png')
geometry=json.loads((P/'full_excerpt_geometry.json').read_text());assert len(geometry)==129 and all(row['pass']for row in geometry)
qa={'purpose':'native24 local garment and body review only; whole scene/episode not approved','original_pcm_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'exact_excerpt_pcm_sha256':hashlib.sha256(wav.read_bytes()).hexdigest(),'native_source_frames':[88,216],'encoded_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'duration_s':float(meta['format']['duration']),'video_frames':int(v['nb_read_frames']),'video_fps':v['avg_frame_rate'],'dimensions':[v['width'],v['height']],'audio_rate':a['sample_rate'],'audio_channels':a['channels'],'audio_source_samples':len(x),'encoded_decoded_audio_samples':len(y),'audio_xcorr_offset_samples':lag,'audio_aligned_correlation':r,'max_head_joint_gap_mm':max(row['head_gap_mm']for row in geometry),'geometry_frames_passed':sum(row['pass']for row in geometry),'global_layer_range':[min(row['layer_global']for row in geometry),max(row['layer_global']for row in geometry)]}
(P/'coherent_excerpt_encode_qa.json').write_text(json.dumps(qa,indent=2));print(qa)
