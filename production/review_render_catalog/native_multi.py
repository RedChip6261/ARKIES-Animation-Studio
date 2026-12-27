import sys
sys.path.insert(0,'src')
from form import *
from render import ready
M,seq=ready()
q=np.fromfile('work/eval/0136.bin','f').reshape(-1,3)
zmin,zmax=q[:,2].min(),q[:,2].max()
print('source bounds',q.min(0),q.max(0))
ims=[]
for a in [0,45,90,180]:
 im=view(M,a,z=(zmin+zmax)/2,h=(zmax-zmin)*1.13,w=480,H=700,dist=4,p=q)
 ims.append(im)
from PIL import ImageDraw,ImageFont
out=Image.new('RGB',(1920,815),'#202A31'); d=ImageDraw.Draw(out)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
d.text((28,20),'ARKIES | AMMAMMA — current approved standing model',font=font,fill='white')
d.text((28,57),'Exact native Blender pose 136 • C++ raster • same model, four genuine views • still design only',font=small,fill='#C6D4D6')
for k,(im,a) in enumerate(zip(ims,['FRONT','THREE-QUARTER','PROFILE','BACK'])):
 out.paste(im,(k*480,90));d.text((k*480+16,790),a,font=small,fill='white')
out.save('../delivery/Ammamma_Current_Four_View.jpg',quality=94)
