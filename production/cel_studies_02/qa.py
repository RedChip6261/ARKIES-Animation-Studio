from PIL import Image,ImageDraw,ImageFont
import sys,re,os,glob
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
for path in glob.glob('r2/*7.png'):
 k=path[3:-5]
 if os.path.exists('r2/'+k+'.jpg'):continue
 a=Image.new('RGB',(928,784),'#1b202a');d=ImageDraw.Draw(a)
 def txt(x,y,t,n=15,c='#ebe2cd'):d.text((x,y),t,font=font(n),fill=c)
 z=float(open('r2/'+k+'.log').read().split('DATA '+k+' ')[1].split()[0])
 txt(36,17,k.replace('_',' ').upper(),26);txt(494,23,'ARKIES     /     ADRISHYA AGNI      •      STUDY 02',14)
 for i in range(8):
  im=Image.open('r2/'+k+str(i)+'.png').convert('RGB')
  x=36+219*(i%4)
  if i<4:
   a.paste(im,(x,65));txt(x+8,457,['Front','Three-quarter','Profile','Back'][i])
  else:a.paste(im.resize((216,216)),(x,488))
  if i==0:
   for cm in range(0,int(z*100)+1,25):
    y=int(257+(z*.5-cm/100)*384/(z*1.1));d.line((36,y,48,y),fill='#595059');txt(4,y-7,str(cm),12)
   colors=im.resize((80,130)).quantize(12)
   palette=colors.getpalette()
   for j,(_,idx) in enumerate(sorted(colors.getcolors(),reverse=True)[1:9]):
    d.rectangle((37+j*39,731,73+j*39,754),fill=tuple(palette[idx*3:idx*3+3]))
 txt(380,733,'cm     /     sampled colours      •      neutral views      /      review only',14)
 a.save('r2/'+k+'.jpg',quality=92)
