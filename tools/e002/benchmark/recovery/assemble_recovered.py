"""Exact corrected noncontiguous representative benchmark, native source frame checkpoints."""
import json,hashlib,subprocess,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;D=P/'benchmark_frames';D.mkdir(exist_ok=True)
ranges=[('opening','opening_recovery_frames',1,216),('pour','pour_benchmark_frames',1,96),('thread','thread_benchmark_frames',25,120),('cup','cup_recovery_frames',18,89)]
def read(name):return json.loads((P/'qa'/name).read_text())
for fn,n in [('opening_prop_actor_audit.json',216),('pour_liquid_repair_qa.json',96),('pour_milk_actor_audit.json',96),('thread_prop_actor_audit.json',96)]:
 a=read(fn);a=a['frames']if isinstance(a,dict)else a;assert len(a)==n and all(q['pass']for q in a),fn
a=read('handoff_all_no_sip_v2_qa.json');assert len(a)==37 and all(not any(q['over'].values()) and not any(v for b in q['rings']for k,v in b.items()if k!='gap_mm') for q in a)
a=read('handoff_liquid_plane_all_qa.json');assert len(a)==72 and all(q['world_plane_z_spread_mm']<.01 and q['min_actual_outer_wall_margin_mm']>0 for q in a)
rows=[]
for seg,d,a,b in ranges:
 for f in range(a,b+1):
  src=P/'scripts'/d/f'{f:04d}.png';data=src.read_bytes();assert data.endswith(b'IEND\xaeB`\x82')
  with Image.open(src)as im:assert im.size==(180,320);im.verify()
  n=len(rows)+1;dst=D/f'{n:04d}.png'
  if dst.exists() or dst.is_symlink():dst.unlink()
  dst.symlink_to(src)
  rows.append({'benchmark_frame':n,'segment':seg,'native_source_frame':f,'sha256':hashlib.sha256(data).hexdigest()})
assert len(rows)==480
(P/'benchmark_frame_manifest.json').write_text(json.dumps(rows,indent=2))
timeline=[
{'benchmark_frames':[1,216],'seconds':[0,9],'canonical_beat':'E002_S1_B1','source_time':'00:01.500–00:10.500 within original 00:00–00:17.200','audio':'exact user D01/D02 PCM','source':'native corrected opener all216 rerendered'},
{'benchmark_frames':[217,312],'seconds':[9,13],'canonical_beat':'E002_S1_B2','source_time':'within 00:17.200–00:34.000','audio':'silent representative action; D03 voice wrong wrist omitted','source':'native corrected pour f1–96, approval pending'},
{'benchmark_frames':[313,408],'seconds':[13,17],'canonical_beat':'E002_S1_B2','source_time':'within 00:17.200–00:34.000, after unrepresented vessel placement','audio':'silent representative action','source':'native corrected thread f25–120, source placement transition absent'},
{'benchmark_frames':[409,480],'seconds':[17,20],'canonical_beat':'E002_S2_B3','source_time':'within 01:22.567–01:40.000','audio':'silent representative action','source':'native directed no-sip cup f18–89; not chronologically continuous with thread'}]
(P/'benchmark_timeline.json').write_text(json.dumps(timeline,indent=2))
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
Dialogue: 0,0:00:00.00,0:00:09.00,Label,,0,0,0,,REPRESENTATIVE BENCHMARK • NOT FINAL\\NS1 B1 | 00:01.5–00:10.5
Dialogue: 0,0:00:09.00,0:00:13.00,Label,,0,0,0,,REPRESENTATIVE BENCHMARK • NOT FINAL\\NS1 B2 | POUR • 00:17.2–00:34.0
Dialogue: 0,0:00:13.00,0:00:17.00,Label,,0,0,0,,REPRESENTATIVE BENCHMARK • NOT FINAL\\NS1 B2 | THREAD • AFTER PLACEMENT
Dialogue: 0,0:00:17.00,0:00:20.00,Label,,0,0,0,,REPRESENTATIVE BENCHMARK • NOT FINAL\\NS2 B3 | CUP • 01:22.6–01:40.0
Dialogue: 1,0:00:00.73,0:00:04.24,Telugu,,0,0,0,,ఈరోజు నీ ముఖంలో\\Nసూర్యుడు లేడే బిడ్డా.
Dialogue: 1,0:00:05.43,0:00:07.90,Telugu,,0,0,0,,నీకు చెప్పడానికి గెలుపు\\Nఏమీ లేదు అమ్మమ్మా.
"""
(P/'benchmark_review.ass').write_text(ass,encoding='utf-8')
audio=P/'audio/Conversation_D01_D02_Original_PCM.wav';out=P/'E002_20s_Representative_Native24_Cinematic_Benchmark_REVIEW_ONLY.mp4'
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-start_number','1','-i',str(D/'%04d.png'),'-i',str(audio),'-vf',f"scale=324:576:flags=bicubic,pad=360:640:18:24:color=0x1a1a1a,ass={P/'benchmark_review.ass'}",'-af','apad=pad_dur=11','-frames:v','480','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart','-t','20',str(out)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]));v=next(q for q in probe['streams']if q['codec_type']=='video');a=next(q for q in probe['streams']if q['codec_type']=='audio')
def pcm(x):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(x),'-vn','-f','s16le','-ac','1','-ar','48000','pipe:1']),dtype='<i2').astype(float)
x=pcm(audio);y=pcm(out)
qa={'frames':int(v['nb_read_frames']),'fps':v['avg_frame_rate'],'duration_s':float(probe['format']['duration']),'display_size':[v['width'],v['height']],'native_source_size':[180,320],'source_audio_samples':len(x),'decoded_audio_samples':len(y),'opening_audio_zero_lag_correlation':float(np.corrcoef(x,y[:len(x)])[0,1]),'max_abs_audio_after_9_1s':float(np.max(np.abs(y[436800:min(len(y),960000)]))),'source_unique_png_hashes':len(set(q['sha256']for q in rows)), 'mp4_sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
print('ENCODE',qa,flush=True);(P/'benchmark_encode_qa.json').write_text(json.dumps(qa,indent=2))
assert qa['frames']==480 and qa['fps']=='24/1' and qa['duration_s']==20.0 and len(x)==432000 and len(y)>=959000 and qa['opening_audio_zero_lag_correlation']>.99
dd=P/'benchmark_decoded';dd.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-y','-v','error','-i',str(out),str(dd/'%04d.png')],check=True);F=sorted(dd.glob('*.png'));assert len(F)==480
qa['decoded_unique_hashes']=len(set(hashlib.sha256(p.read_bytes()).hexdigest()for p in F))
for j in range(8):
 fs=F[j*60:(j+1)*60];im=Image.new('RGB',(10*90,6*178),'#eee');d=ImageDraw.Draw(im)
 for i,f in enumerate(fs):
  xx=(i%10)*90;yy=(i//10)*178;im.paste(Image.open(f).convert('RGB').resize((90,160)),(xx,yy+18));d.text((xx+2,yy+2),f'{j*60+i+1:03d}',fill='black')
 im.save(P/f'Benchmark_Decoded_{j+1:02d}.png')
(P/'benchmark_encode_qa.json').write_text(json.dumps(qa,indent=2));print('BENCHMARK_QA',qa,flush=True)
