"""3.75s review with only 3s new actual native wide and 0.75s audited facial close tail."""
import json,wave,hashlib,subprocess,numpy as np,shutil
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;qa=json.loads((P/'pallu_blouse_combined_audit.json').read_text());assert len(qa)==96 and all(r['pass']for r in qa);equiv=json.loads((P/'tail_cache_visual_equivalence.json').read_text());assert equiv['frames']==equiv['occlusion_frames']==18 and equiv['pallu_visible_endpoints']==equiv['blouse_not_occluded']==0 and max(z['max_abs_8bit']for z in equiv['samples'])<=1
old=P.parent/'e002_acting_recovery';src=old/'D01_Exact_4s_Original_PCM_Excerpt.wav';ref={x['source_frame']:x['sha256']for x in json.loads((old/'face_d01_frame_manifest.json').read_text())};F=P/'matched_acting_frames';T=P/'acting_review_frames';T.mkdir(exist_ok=True);rows=[]
for f in range(16,106):
 q=F/f'{f:04d}.png' if f<88 else old/'face_d01_native_frames'/f'{f:04d}.png';data=q.read_bytes();assert data.endswith(b'IEND\xaeB`\x82');sha=hashlib.sha256(data).hexdigest()
 if f>=88:assert sha==ref[f]
 with Image.open(q)as im:assert im.size==(180,320);im.verify()
 shutil.copyfile(q,T/f'{f:04d}.png');rows.append({'source_frame':f,'native_frame_origin':'new_corrected_wide'if f<88 else 'reused_exact_original_close_visual_equivalence_verified','sha256':sha})
(P/'combined_acting_frame_manifest.json').write_text(json.dumps(rows,indent=2));wav=P/'D01_Original_PCM_Excerpt_3p75s.wav'
with wave.open(str(src),'rb')as a:
 assert a.getframerate()==48000 and a.getnchannels()==1 and a.getsampwidth()==2 and a.getnframes()==192000;a.setpos(12000);b=a.readframes(180000);assert len(b)==360000
 with wave.open(str(wav),'wb')as w:w.setparams((1,2,48000,180000,'NONE','not compressed'));w.writeframes(b)
ass=(old/'face_d01_review.ass').read_text();ass=ass.replace('0:00:04.00,Label','0:00:03.75,Label').replace('D01 FACIAL ACTING REVIEW • NOT FINAL','D01 BODY + CLOTH REVIEW • NOT FINAL').replace('Native frames 10–105 | original voice','72 new + 18 audited cache | original voice').replace('0:00:00.36,0:00:03.86,Telugu','0:00:00.11,0:00:03.61,Telugu');(P/'combined_acting_review.ass').write_text(ass,encoding='utf-8')
out=P/'E002_D01_Body_Cloth_Acting_Diagnostic_REVIEW_ONLY.mp4';subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-start_number','16','-i',str(T/'%04d.png'),'-i',str(wav),'-vf',f"scale=324:576:flags=bicubic,pad=360:640:18:24:color=0x1a1a1a,ass={P/'combined_acting_review.ass'}",'-frames:v','90','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart','-t','3.75',str(out)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]));v=next(q for q in probe['streams']if q['codec_type']=='video')
def pcm(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-vn','-f','s16le','-ac','1','-ar','48000','pipe:1']),dtype='<i2').astype(float)
x=pcm(wav);y=pcm(out);n=min(len(x),len(y));q={'source_native_frames':90,'fresh_native_frames':72,'reused_exact_source_frames':18,'duration':float(probe['format']['duration']),'fps':v['avg_frame_rate'],'native_resolution':'180x320','encoded_review_resolution':'360x640','native_frames_decoded':int(v['nb_read_frames']),'source_pcm_samples':len(x),'decoded_pcm_samples':len(y),'decoded_alignment_corr':float(np.corrcoef(x[:n],y[:n])[0,1]),'original_lead_silence_removed_s':.25,'source_unique_frames':len(set(z['sha256']for z in rows)),'mp4_sha256':hashlib.sha256(out.read_bytes()).hexdigest()};assert q['source_native_frames']==q['native_frames_decoded']==90 and q['duration']==3.75 and q['fps']=='24/1' and q['decoded_alignment_corr']>.99
D=P/'acting_review_decoded';D.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-y','-v','error','-i',str(out),str(D/'%04d.png')],check=True);files=sorted(D.glob('*.png'));assert len(files)==90;q['decoded_unique_frames']=len(set(hashlib.sha256(f.read_bytes()).hexdigest()for f in files));assert q['decoded_unique_frames']==90
# Actual sampled full decoded timeline, no simulated output. Source frame labels.
S=Image.new('RGB',(6*120,4*234),'white');d=ImageDraw.Draw(S)
for j,k in enumerate(range(0,90,4)):
 f=files[k];x=(j%6)*120;y=(j//6)*234;S.paste(Image.open(f).convert('RGB').resize((120,213)),(x,y+20));d.text((x+2,y+3),f'f{k+16:03d}',fill='black')
S.save(P/'E002_D01_Body_Cloth_Acting_Diagnostic_Decoded_Sheet.jpg',quality=94);(P/'combined_acting_review_qa.json').write_text(json.dumps(q,indent=2));print(json.dumps(q,indent=2))
