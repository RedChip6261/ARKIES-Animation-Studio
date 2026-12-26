from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
r=Path(__file__).resolve().parent
def font(sz,bold=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
im=Image.new('RGB',(1050,1125),'#151923');d=ImageDraw.Draw(im)
d.text((20,14),'E002 Scene 3 • opening source recovery / RED',font=font(27,True),fill='#ffcc8d')
d.text((20,50),'32 native Cycles samples • 240 × 426 actual frames • timings matched, cameras deliberately revised',font=font(16),fill='#d8dce8')
old=Image.open(r/'E002_S3_Native_Layout_Diagnostic_Sheet.png')
# matched frame pairs for F1,89,220, not identical-camera comparisons
labels=[('F0001 | 100.000s','Lid: still oversized; old hand crowd reduced',(20,55,380,695)),('F0089 | 103.667s','Hearth darker; noncontact reach beside lid',(420,55,780,695)),('F0220 | 109.125s','Wider coverage, cup still obscured',(20,755,380,1395))]
for i,(title,note,box) in enumerate(labels):
 x=20+i*345
 d.text((x,85),title,font=font(17,True),fill='#ffffff')
 before=old.crop(box);before.thumbnail((160,284));im.paste(before,(x,112));d.text((x,402),'Before',font=font(15),fill='#cbd4e7')
 frame=[1,89,220][i];after=Image.open(r/f'S3_Stove_V5_F{frame:04d}.png');after.thumbnail((160,284));im.paste(after,(x+165,112));d.text((x+165,402),'V5 candidate',font=font(15),fill='#cbd4e7')
 for j,line in enumerate(__import__('textwrap').wrap(note,39)):d.text((x,426+j*20),line,font=font(14),fill='#ffbea5')
d.text((20,495),'Additional actual diagnostics (not approved)',font=font(22,True),fill='#ffcc8d')
for i,(path,title,note) in enumerate([(r/'S3_Stove_V5_F0273.png','F0273 | 111.333s','Lid reads; boiling is not evident. Hands remain crowded in background.'),(r/'S3_Stove_V6_F0220.png','F0220 | alternate camera','Rejected: same grip; cup still not clearly readable.')]):
 x=20+i*510
 if path.exists():
  a=Image.open(path);im.paste(a,(x,535));d.text((x+252,535),title,font=font(16,True),fill='#ffffff')
  for j,line in enumerate(__import__('textwrap').wrap(note,30)):d.text((x+252,565+j*20),line,font=font(14),fill='#ffbea5')
d.text((20,1005),'Geometry: exact S2 cut, 30 sampled frames clear in scoped checks; not a global motion pass.',font=font(17),fill='#dbe7da')
d.text((20,1038),'No hand-to-lid contact claimed. Hair touch, actual thread tightening, acoustic lip sync still RED.',font=font(17),fill='#ffc3af')
im.save(r/'E002_S3_Opening_Stove_Matched_Diagnostic_Sheet.jpg',quality=91)
