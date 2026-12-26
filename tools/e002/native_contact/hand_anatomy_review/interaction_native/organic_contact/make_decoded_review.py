from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib
p=Path.cwd(); d=p/'decoded'; fs=sorted(d.glob('*.png'));assert len(fs)==96,len(fs)
ft='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font=lambda n,b=False:ImageFont.truetype(bold if b else ft,n)
seq=[(1,'Approach'),(12,'Hand preparation'),(24,'Support'),(36,'Reach'),(40,'Pinch begins'),(49,'Hold'),(58,'Thread tension'),(66,'Hold / settle'),(68,'Index opening'),(72,'Release'),(84,'Withdrawal'),(96,'Rest')]
w,h=760,1496; im=Image.new('RGB',(w,h),(35,31,28)); draw=ImageDraw.Draw(im); draw.text((18,14),'AMMAMMA • NATIVE HAND CONTACT',font=font(25,True),fill='#f4deb8');draw.text((18,48),'Four-second review • actual decoded frames at native 180 × 320',font=font(15),fill='#ddd2bf')
for i,(k,label) in enumerate(seq):
 x=18+(i%4)*185;y=88+(i//4)*365; pic=Image.open(fs[k-1]).convert('RGB');assert pic.size==(180,320); im.paste(pic,(x,y));draw.text((x,y+323),f'{(k-1)/24:.2f}s | frame {k+24}',font=font(12),fill='#f6e2bd');draw.text((x,y+340),label,font=font(13,True),fill='#f2f0eb')
im=im.crop((0,0,w,1190));im.save('E002_Organic_Arm_Contact_Decoded_Sheet.png')
# Four actual macro frames, shown enlarged for reading, not enhanced.
seq=[(40,'Pinch'),(58,'Hold / tension'),(68,'Index release'),(72,'Separation')]; sheet=Image.new('RGB',(760,1440),(34,29,25));q=ImageDraw.Draw(sheet);q.text((18,16),'THREAD CONTACT • MACRO DETAIL',font=font(25,True),fill='#f4deb8');q.text((18,48),'Actual decoded native frames, 2× display enlargement',font=font(16),fill='#ddd2bf')
for i,(k,label) in enumerate(seq):
 x=14+(i%2)*372;y=86+(i//2)*672;pic=Image.open(fs[k-1]).convert('RGB').resize((360,640),Image.Resampling.NEAREST);sheet.paste(pic,(x,y));q.text((x,y+642),f'{(k-1)/24:.2f}s | f{k+24} | {label}',font=font(16,True),fill='#f4e5ca')
sheet.save('E002_Organic_Arm_Contact_Macro_Decoded.png')
probe=json.load(open('final_ffprobe.json'));st=probe['streams'];assert len(st)==1 and st[0]['codec_type']=='video' and st[0]['nb_frames']=='96' and st[0]['r_frame_rate']=='24/1' and st[0]['width']==180 and st[0]['height']==320 and abs(float(probe['format']['duration'])-4)<0.0001
checks=[x.split(',')[-1].strip() for x in open('final_decode_framemd5.txt') if not x.startswith('#')];assert len(checks)==96
print('Decoded valid frames:',len(fs),'unique hashes:',len(set(checks)))
for f in ['E002_Organic_Arm_Contact_Review_Only.mp4','E002_Organic_Arm_Contact_Decoded_Sheet.png','E002_Organic_Arm_Contact_Macro_Decoded.png']:print(f,hashlib.sha256(open(f,'rb').read()).hexdigest())
