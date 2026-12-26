"""20.000s representative native24 review. Exact existing source frames reused only where audited.
No chronological continuity claim between selected canonical beats. No new audio."""
import json,hashlib,os,subprocess,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;Q=P.parent/'motion';dirs={
'opening_prefix':P/'opening_corrected_prefix_frames',
'opening_tail':Q/'conversation_native/garment_constraint_rebuild/coherent_excerpt_frames',
'pour':P/'pour_benchmark_frames',
'thread':P/'thread_benchmark_frames',
'cup':P/'cup_no_sip_frames'}
ranges=[('opening_prefix',1,87),('opening_tail',88,216),('pour',1,96),('thread',25,120),('cup',18,89)]
# Do not reuse old pour/thread visual files: corrected actual props only.
scene1=P.parent/'scene1_production'
pour_liquid=json.loads((scene1/'pour_liquid_repair_qa.json').read_text())
pour_actor=json.loads((scene1/'pour_milk_actor_audit.json').read_text())
assert len(pour_liquid)==96 and all(q['pass']for q in pour_liquid)
assert not pour_actor['changed_nonmilk'] and len(pour_actor['frames'])==96 and all(q['pass']for q in pour_actor['frames'])
# Thread actor/cloth replay must pass on new static prop candidate.
thread_actor=json.loads((scene1/'thread_prop_actor_audit.json').read_text())
thread_frames=thread_actor['frames'] if isinstance(thread_actor,dict) else thread_actor
assert len(thread_frames)==96 and all(q['pass']for q in thread_frames)
# All opening poses scoped geometry pass, including newly corrected static props; matched unchanged-tail actual stills.
new_op=json.loads((scene1/'opening_prop_actor_audit.json').read_text());assert len(new_op)==216 and all(x['pass']for x in new_op)
tail_compare=json.loads((P/'opening_tail_reuse_qa.json').read_text());assert tail_compare['pass'] and len(tail_compare['samples'])==5
# No-sip new source independently checked.
op=json.loads((P/'opening_prefix_geometry.json').read_text());ot=json.loads((Q/'conversation_native/garment_constraint_rebuild/full_excerpt_geometry.json').read_text());assert len(op)==87 and len(ot)==129 and all(x['pass'] for x in op+ot)
cupqa=json.loads((P/'handoff_all_no_sip_v2_qa.json').read_text());assert len(cupqa)==37 and [q['frame'] for q in cupqa]==list(range(53,90)) and all(not any(q['over'].values()) and not any(v for b in q['rings'] for k,v in b.items() if k!='gap_mm') for q in cupqa)
liquid=json.loads((P/'handoff_liquid_plane_all_qa.json').read_text());assert len(liquid)==72 and all(q['world_plane_z_spread_mm']<.01 and q['min_actual_outer_wall_margin_mm']>0 for q in liquid)
D=P/'benchmark_frames';D.mkdir(exist_ok=True);rows=[];n=0
for seg,a,b in ranges:
 for f in range(a,b+1):
  src=dirs[seg]/f'{f:04d}.png';assert src.is_file() and src.read_bytes().endswith(b'IEND\xaeB`\x82'),src
  with Image.open(src)as im:assert im.size==(180,320),(src,im.size)
  n+=1;dst=D/f'{n:04d}.png'
  if dst.exists()or dst.is_symlink():dst.unlink()
  dst.symlink_to(src.resolve())
  rows.append({'benchmark_frame':n,'segment':seg,'native_source_frame':f,'sha256':hashlib.sha256(src.read_bytes()).hexdigest()})
assert n==480
(P/'benchmark_frame_manifest.json').write_text(json.dumps(rows,indent=2))
timeline=[
{'benchmark_frames':[1,216],'benchmark_seconds':[0,9],'source':'opening corrected static props native f1–87 + unchanged close f88–216 reused after matched corrected-source actual stills; exact D01/D02; canonical time offset 1.5 s','canonical_beat':'E002_S1_B1','canonical_time':'00:01.500–00:10.500 within 00:00–00:17.200','audio':'original user D01/D02 exact combined PCM'},
{'benchmark_frames':[217,312],'benchmark_seconds':[9,13],'source':'native corrected pour f1–96, actual liquid containment corrected; approval pending','canonical_beat':'E002_S1_B2','canonical_time':'within 00:17.200–00:34.000, exact production placement unassigned','audio':'silent representative action; D03 wrong left wrist omitted'},
{'benchmark_frames':[313,408],'benchmark_seconds':[13,17],'source':'native approved thread contact f25–120 with corrected static stool props; placement transition intentionally not included in this noncontiguous benchmark','canonical_beat':'E002_S1_B2','canonical_time':'within 00:17.200–00:34.000 after pour/placement','audio':'silent representative action, no invented voice'},
{'benchmark_frames':[409,480],'benchmark_seconds':[17,20],'source':'native cup receipt f18–52 and newly authored no-sip settle f53–89; holds cup low','canonical_beat':'E002_S2_B3','canonical_time':'within 01:22.567–01:40.000; noncontiguous source time','audio':'silent representative action, no invented voice'}]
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
audio=Q/'conversation_native/Conversation_D01_D02_Original_PCM.wav';out=P/'E002_20s_Representative_Native24_Cinematic_Benchmark_REVIEW_ONLY.mp4'
# Source native 180x320; display 324x576 in 360x640 review matte. No upscale-quality claim.
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-start_number','1','-i',str(D/'%04d.png'),'-i',str(audio),'-vf',f"scale=324:576:flags=bicubic,pad=360:640:18:24:color=0x1a1a1a,ass={P/'benchmark_review.ass'}",'-af','apad=pad_dur=11','-frames:v','480','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart','-t','20',str(out)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]));v=next(q for q in probe['streams']if q['codec_type']=='video');a=next(q for q in probe['streams']if q['codec_type']=='audio')
def pcm(x):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(x),'-vn','-f','s16le','-ac','1','-ar','48000','pipe:1']),dtype='<i2').astype(float)
x=pcm(audio);y=pcm(out);assert len(x)==432000 and len(y)>=960000
qa={'frames':int(v['nb_read_frames']),'fps':v['avg_frame_rate'],'duration_s':float(probe['format']['duration']),'display_size':[v['width'],v['height']],'native_source_size':[180,320],'source_audio_samples':len(x),'decoded_audio_samples':len(y),'opening_audio_zero_lag_correlation':float(np.corrcoef(x,y[:len(x)])[0,1]),'max_abs_audio_after_9_1s':float(np.max(np.abs(y[436800:960000]))),'source_unique_png_hashes':len(set(q['sha256']for q in rows))}
assert qa['frames']==480 and qa['fps']=='24/1' and qa['duration_s']==20.0 and qa['opening_audio_zero_lag_correlation']>.99
# Verify actual decoded timing and review all chronological images.
dd=P/'benchmark_decoded';dd.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-y','-v','error','-i',str(out),str(dd/'%04d.png')],check=True);F=sorted(dd.glob('*.png'));assert len(F)==480
qa['decoded_unique_hashes']=len(set(hashlib.sha256(p.read_bytes()).hexdigest()for p in F));qa['mp4_sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
for j in range(8):
 fs=F[j*60:(j+1)*60];im=Image.new('RGB',(10*90,6*178),'#eee');d=ImageDraw.Draw(im);Fnt=ImageFont.truetype(font,10)
 for i,f in enumerate(fs):
  xx=(i%10)*90;yy=(i//10)*178;im.paste(Image.open(f).convert('RGB').resize((90,160)),(xx,yy+18));d.text((xx+2,yy+2),f'{j*60+i+1:03d} {(j*60+i)/24:.2f}s',font=Fnt,fill='black')
 im.save(P/f'Benchmark_Decoded_{j+1:02d}.png')
(P/'benchmark_encode_qa.json').write_text(json.dumps(qa,indent=2));print('BENCHMARK_QA',qa,flush=True)
