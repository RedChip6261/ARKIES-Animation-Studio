from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
try:
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
 small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except OSError:font=small=ImageFont.load_default()
im=Image.new('RGB',(560,1142),(16,17,19));d=ImageDraw.Draw(im)
d.text((14,12),'AMMAMMA • WRIST & BANGLES',font=font,fill='#f4f2ed')
d.text((14,43),'Before (same camera)',font=small,fill='#edc8b5')
d.text((288,43),'After • local volume correction',font=small,fill='#def4d8')
for idx,sd in enumerate('lr'):
 y=94+idx*520
 for col,folder in enumerate(['before','after_final']):
  src=Image.open(f'{folder}/0082_{sd}.png').convert('RGB')
  im.paste(src,(5+275*col,y))
d.text((15,72),'LEFT wrist + active hand',font=small,fill='#ffffff')
d.text((15,592),'RIGHT wrist + support hand',font=small,fill='#ffffff')
d.text((15,1106),'Same native flexed pose, frame 82. Not artwork or upscaling.',font=small,fill='#dadada')
im.save('Ammamma_Wrist_Thickness_Before_After.jpg',quality=96,subsampling=0)
