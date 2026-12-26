from pathlib import Path
import json,hashlib,gzip,subprocess,math
from PIL import Image,ImageDraw,ImageFont
rows=json.loads(Path('organic_all_frames_qa.json').read_text())
assert [r['frame']for r in rows]==list(range(1,145))
old=json.loads(Path('../wrist_recovery/wrist_recovery_independent_all_frames.json').read_text())
keys=['wrist_self_nonadjacent','actor_skin','elder_interhands','skin_saree','skin_blouse','cloth_hero','blouse_hero','ring_ring']
summary={k:max(r[k]for r in rows)for k in keys}
summary['elder_hand_self_max']={sd:max(r['elder_hand_self'][sd]for r in rows)for sd in 'lr'}
rings={}
for n in rows[0]['bangles']:
 rings[n]={k:max(r['bangles'][n][k]for r in rows)for k in ['skin','Krishna','saree','blouse']}
 rings[n]['nearest_skin_range_mm']=[min(r['bangles'][n]['nearest_skin_mm']for r in rows),max(r['bangles'][n]['nearest_skin_mm']for r in rows)]
summary['bangles']=rings;summary['native_frames']=len(rows)
summary['yarn_pinching_gap_max_delta_mm']={i:max(abs(r['yarn_pad_gap_mm'][i]-o['tail_pad_gaps'][i]['gap_mm'])for r,o in zip(rows,old))for i in ('1','2')}
assert all(summary[k]==0 for k in keys) and all(x==0 for x in summary['elder_hand_self_max'].values()) and all(r[k]==0 for r in rings.values()for k in ['skin','Krishna','saree','blouse'])
# Verify archived actual MP4, not simply source still count.
video='E002_Ammamma_Organic_Wrist_Motion_Review.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate,nb_frames,duration,codec_type','-of','json',video],text=True))
v=probe['streams'][0];assert v['width']==180 and v['height']==320 and v['r_frame_rate']=='24/1' and int(v['nb_frames'])==48 and abs(float(v['duration'])-2)<.001 and len(probe['streams'])==1
decoded=subprocess.check_output(['ffmpeg','-v','error','-i',video,'-f','framemd5','-'],text=True)
md=[x.split(',')[-1].strip() for x in decoded.splitlines()if x and not x.startswith('#')]
assert len(md)==48
summary['motion_video']={**v,'decoded_frames':len(md),'unique_decoded_checksums':len(set(md)),'source_frames':[64,111],'silent':True}
summary['source_sha256']=hashlib.sha256(Path('E002_Ammamma_Wrist_Organic_Volume_Candidate.blend').read_bytes()).hexdigest()
summary['video_sha256']=hashlib.sha256(Path(video).read_bytes()).hexdigest()
summary['sheet_sha256']=hashlib.sha256(Path('Ammamma_Wrist_Thickness_Before_After.jpg').read_bytes()).hexdigest()
Path('final_wrist_review_summary.json').write_text(json.dumps(summary,indent=2))
with gzip.open('organic_all_frames_qa.json.gz','wb',compresslevel=9) as out:out.write(Path('organic_all_frames_qa.json').read_bytes())
# Chronological actual rendered sequence sheet across whole two-second test.
nums=[64,70,76,82,88,94,100,106,111]
sheet=Image.new('RGB',(3*186,3*350+34),(17,18,20));d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
d.text((9,9),'Native 24 fps / 2 s wrist and thread motion proof',font=font,fill='white')
for i,n in enumerate(nums):
 x=(i%3)*186+3;y=(i//3)*350+34
 d.text((x+3,y+4),f'Frame {n} / {(n-64)/24:.2f}s',font=font,fill='white')
 sheet.paste(Image.open(f'motion_frames/{n:04d}.png').convert('RGB'),(x,y+24))
sheet.save('Ammamma_Wrist_Motion_Frame_Review.jpg',quality=95,subsampling=0)
print(json.dumps(summary,indent=2))
