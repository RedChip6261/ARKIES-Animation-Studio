import json,wave,hashlib,subprocess,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;F=P/'face_d01_native_frames';source=P.parent/'e002_benchmark_recovery/audio/Conversation_D01_D02_Original_PCM.wav';qa=json.loads((P/'face_motion_geometry.json').read_text());assert len(qa)==96 and all(x['pass']for x in qa)
rows=[]
for f in range(10,106):
 p=F/f'{f:04d}.png';b=p.read_bytes();assert b.endswith(b'IEND\xaeB`\x82')
 with Image.open(p) as i:assert i.size==(180,320);i.verify()
 rows.append({'source_frame':f,'sha256':hashlib.sha256(b).hexdigest()})
(P/'face_d01_frame_manifest.json').write_text(json.dumps(rows,indent=2))
wav=P/'D01_Exact_4s_Original_PCM_Excerpt.wav'
with wave.open(str(source),'rb')as a:
 assert a.getframerate()==48000 and a.getnchannels()==1 and a.getsampwidth()==2
 a.setpos(18000);b=a.readframes(192000);assert len(b)==384000
 with wave.open(str(wav),'wb')as w:w.setparams((1,2,48000,192000,'NONE','not compressed'));w.writeframes(b)
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 360
PlayResY: 640
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Label,DejaVu Sans,10,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,4,4,2,1
Style: Telugu,Noto Sans Telugu,16,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,2,12,12,3,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:04.00,Label,,0,0,0,,D01 FACIAL ACTING REVIEW • NOT FINAL\\NNative frames 10–105 | original voice
Dialogue: 1,0:00:00.36,0:00:03.86,Telugu,,0,0,0,,ఈరోజు నీ ముఖంలో\\Nసూర్యుడు లేడే బిడ్డా.
"""
(P/'face_d01_review.ass').write_text(ass,encoding='utf-8')
out=P/'E002_V4_Connected_D01_4s_Facial_Review_ONLY.mp4'
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-start_number','10','-i',str(F/'%04d.png'),'-i',str(wav),'-vf',f"scale=324:576:flags=bicubic,pad=360:640:18:24:color=0x1a1a1a,ass={P/'face_d01_review.ass'}",'-frames:v','96','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart','-t','4',str(out)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]));v=next(q for q in probe['streams']if q['codec_type']=='video')
def pcm(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-vn','-f','s16le','-ac','1','-ar','48000','pipe:1']),dtype='<i2').astype(float)
x=pcm(wav);y=pcm(out);m=min(len(x),len(y));q={'native_frames':int(v['nb_read_frames']),'duration':float(probe['format']['duration']),'fps':v['avg_frame_rate'],'source_pcm_samples':len(x),'decoded_pcm_samples':len(y),'decoded_alignment_corr':float(np.corrcoef(x[:m],y[:m])[0,1]),'source_unique_frames':len(set(r['sha256']for r in rows)),'mp4_sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
assert q['native_frames']==96 and q['duration']==4.0 and q['fps']=='24/1'and q['decoded_alignment_corr']>.99 and len(y)>=191000
D=P/'face_d01_decoded';D.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-y','-v','error','-i',str(out),str(D/'%04d.png')],check=True);files=sorted(D.glob('*.png'));assert len(files)==96;q['decoded_unique_frames']=len(set(hashlib.sha256(f.read_bytes()).hexdigest()for f in files))
for j in range(4):
 im=Image.new('RGB',(6*120,4*232),'white');dd=ImageDraw.Draw(im)
 for i,f in enumerate(files[j*24:j*24+24]):
  x=i%6*120;y=i//6*232;im.paste(Image.open(f).convert('RGB').resize((120,213)),(x,y+19));dd.text((x+2,y+3),f'f{int(f.stem)+9:03d}',fill='black')
 im.save(P/f'Face_D01_Decoded_{j+1}.jpg',quality=93)
(P/'face_d01_encode_qa.json').write_text(json.dumps(q,indent=2));print(q,flush=True)
