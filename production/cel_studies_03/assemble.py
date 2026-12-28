from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
for k in sys.argv[1:]:
 name=dict(lakshmi='Lakshmi   /   Ammamma',tata='Tata Rudrayya',ila='Ila',karthik='Karthik')[k]
 sheet=Image.new('RGB',(1500,1016),'#182129');d=ImageDraw.Draw(sheet)
 def label(x,y,s,n=17,c='#efdfc8'):d.text((x,y),s,font=font(n),fill=c)
 label(36,19,name,34);label(1020,33,'ARKIES     /     ADRISHYA AGNI     •     03',19)
 before=Image.open('r2/'+k+'.jpg').convert('RGB')
 for j,x in enumerate([34,768]):
  label(x,88,['02    /    PRIOR STUDY','03    /    REVISED GEOMETRY'][j],19,'#f2c57e')
  for i in range(4):
   im=before.crop((36+219*i,65,252+219*i,449)) if not j else Image.open('r3/'+k+str(i)+'.png')
   sheet.paste(im.resize((171,304),Image.Resampling.LANCZOS),(x+176*i,127))
   label(x+6+176*i,443,['Front','Three-quarter','Profile','Back'][i])
  for i in range(3):
   t=[0,1,3][i]
   im=before.crop((36+219*t,488,252+219*t,704)) if not j else Image.open('r3/'+k+str(i+4)+'.png')
   sheet.paste(im.resize((230,230),Image.Resampling.LANCZOS),(x+235*i,490))
 label(35,743,'03    /    PROFILE AND CONTACT DETAILS',18,'#f2c57e')
 for i,(idx,box) in enumerate([(2,(47,90,227,270)),(0,(45,207,225,387)),(3,(45,104,225,284)),(6,(80,72,280,272))]):
  sheet.paste(Image.open('r3/'+k+str(idx)+'.png').crop(box).resize((198,198)),(36+i*209,787))
 label(918,810,'BLENDER     /     CYCLES',21);label(918,862,'Neutral study   •   24 fps rig',19);label(918,931,'REVIEW ONLY     /     NOT APPROVED',19,'#efbf80')
 sheet.save('r3/'+k+'.jpg',quality=94,subsampling=0)
