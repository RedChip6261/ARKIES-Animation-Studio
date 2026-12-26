import subprocess as S,json,hashlib,wave,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
F=P/'frames';n=216;fps=24
files=sorted(F.glob('*.png'));assert len(files)==n and [int(f.stem)for f in files]==list(range(1,n+1))
mp=P/'E002_Native_Conversation_Review_Only.mp4';clean=P/'E002_Native_Conversation_Clean_Review.mp4';wav=P/'Conversation_D01_D02_Original_PCM.wav';sub=P/'Conversation_D01_D02.te.srt'
def run(cmd):S.run(cmd,check=True)
common=['ffmpeg','-loglevel','error','-y','-framerate','24','-start_number','1','-i',str(F/'%04d.png'),'-i',str(wav)]
tail=['-c:v','libx264','-crf','18','-preset','fast','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','128k','-ar','48000','-ac','1','-t','9.000','-movflags','+faststart']
run(common+tail+[str(clean)])
# Overlay intended dialogue only, Unicode shaping by libass/Noto Telugu, phone-safe.
vf="subtitles='"+str(sub)+ "':force_style='FontName=Noto Sans Telugu,FontSize=15,MarginV=34,MarginL=10,MarginR=10,Outline=1,Shadow=0,BorderStyle=1,Alignment=2'"
run(common+['-vf',vf]+tail+[str(mp)])
decoded=P/'decoded';decoded.mkdir(exist_ok=True)
run(['ffmpeg','-loglevel','error','-y','-i',str(mp),'-vsync','0',str(decoded/'%04d.png')])
frames=sorted(decoded.glob('*.png'));assert len(frames)==n
md5s=[hashlib.md5(f.read_bytes()).hexdigest()for f in frames]
probe=json.loads(S.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(mp)]))
# PCM source-to-decoded AAC alignment: actual decoded audio, detect lag and correlation.
raw=S.check_output(['ffmpeg','-v','error','-i',str(mp),'-map','0:a:0','-f','s16le','-ac','1','-ar','48000','-'])
dec=np.frombuffer(raw,np.int16).astype(np.float64)
with wave.open(str(wav),'rb') as w:orig=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)
from scipy.signal import correlate,correlation_lags
co=correlate(dec,orig,method='fft');lags=correlation_lags(len(dec),len(orig));mask=np.abs(lags)<=4800;lag=int(lags[mask][np.argmax(co[mask])]);ncompare=min(len(orig),len(dec)-max(0,lag));a=orig[max(0,-lag):ncompare];b=dec[max(0,lag):max(0,lag)+len(a)];a,b=a[:min(len(a),len(b))],b[:min(len(a),len(b))];corr=float(np.corrcoef(a,b)[0,1])
assert abs(lag)<48 and corr>.98,(lag,corr)
picks=[1,15,35,58,82,101,121,135,151,174,190,216]
flat=Image.new('RGB',(4*192,3*369+60),(34,28,24));d=ImageDraw.Draw(flat)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
d.text((12,7),'NATIVE TELUGU CONVERSATION • D01 / D02',font=font,fill=(255,219,163))
d.text((12,33),'9s actual decoded 24fps • original Gemini PCM cue excerpt • visual review only',font=small,fill=(236,222,202))
for i,f in enumerate(picks):
 x=(i%4)*192+6;y=60+(i//4)*369
 im=Image.open(decoded/f'{f:04d}.png').convert('RGB');flat.paste(im,(x,y))
 t=(f-1)/24;label='Ammamma' if .733<=t<=4.237 else 'Krishna' if 5.433<=t<=7.9015 else 'Listening / rest'
 d.text((x,y+324),f'{t:.2f}s / f{f:03d}',font=small,fill=(255,221,161));d.text((x,y+340),label,font=small,fill='white')
flat.save(P/'E002_Native_Conversation_Decoded_Sheet.png')
q=dict(native_frames=n,decoded_frames=len(frames),unique_decoded_pngs=len(set(md5s)),video_width=180,video_height=320,video_duration=9.0,decoded_audio_samples=len(dec),original_audio_samples=len(orig),decoded_audio_lag_samples=lag,decoded_audio_correlation=corr,source_pcm_sha256=hashlib.sha256(orig.astype('<i2').tobytes()).hexdigest(),mp4_sha256=hashlib.sha256(mp.read_bytes()).hexdigest(),probe=probe)
(P/'conversation_encode_qa.json').write_text(json.dumps(q,indent=2));print({k:v for k,v in q.items()if k!='probe'})
