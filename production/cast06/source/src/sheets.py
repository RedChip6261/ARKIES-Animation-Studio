"""Compose vector typesetting and original illustrated plates for the design volume.
The whitespace analysis finds gutters on existing boards. All placement and clipping
is page-native. The character illustrations themselves remain independent assets.
"""
import numpy as np,sys,os,csv,json,subprocess,functools
from pathlib import Path
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]
os.chdir(root)
content={k:v for k,*v in [a.split('|') for a in open('src/character_notes.txt').read().splitlines()]}
roles=list(content)
names={'lakshmi':'Ammamma Lakshmi','tata':'Tata Rudrayya','dronavarma':'Acharya Dronavarma','karthik_follower':'Karthik’s Follower','family_a':'Household · Woman','family_b':'Household · Man','family_c':'Household · Elder','family_d':'Household · Boy','child':'Village Girl','boy':'Village Boy','king':'The King','elder':'Mountain Elder','sister':'Younger Sister'}
def name(r):return names.get(r,r.replace('_',' ').title())
spec=json.load(open('src/designs.json'))['roles']
order=[r for r in roles[3:] if r!='chinni']+['chinni']+roles[:3]
boards=[order[4*k:4*k+4] for k in range(8)]+[order[32:35],order[35:]]
def lookup(r):
 i=next(j for j,b in enumerate(boards) if r in b)
 return i,boards[i].index(r)
def encode(f):
 dest=f.with_suffix('.jpg')
 if not dest.exists() or dest.stat().st_mtime<f.stat().st_mtime:
  subprocess.run(['convert',str(f),'-sampling-factor','4:4:4','-strip','-quality','91',str(dest)],check=True)
@functools.lru_cache(None)
def analyze(k):
 f=Path('concepts')/(k+'.png')
 if not f.exists():f=f.with_suffix('.jpg')
 # Read luminance for whitespace measurement only.
 im=np.asarray(Image.open(f));mask=im[:,:,:3].min(axis=-1)<210
 nr=3 if k.startswith('f') else 1; nc=len(boards[int(k[-1])])
 h,w=mask.shape
 def gutters(arr,n):
  a=len(arr);bounds=[0]
  for j in range(1,n):
   t=j*a/n;b=int(t-.34*a/n);e=int(t+.34*a/n)
   cost=arr[b:e]+.005*abs(np.arange(b,e)-t)
   bounds.append(b+cost.argmin())
  return bounds+[a]
 Y=gutters(mask.sum(axis=1),nr)
 data=[]
 for j,(y0,y1) in enumerate(zip(Y,Y[1:])):
  M=mask[y0:y1];X=gutters(M.sum(axis=0),nc)
  edges=[np.full(y1-y0,x) for x in X]
  for i,x in enumerate(X[1:-1],1):
   if not np.any(M[:,x]):continue
   # Trace the nearest clear route between two silhouettes on the page.
   a=max(1,int(w*(i-.33)/nc));b=min(w-1,int(w*(i+.33)/nc))
   D=M[:,a:b];d=(abs(np.arange(a,b)-x)/50)**2*.022
   penalty=1000*D.astype(float)+d
   for q in (1,2,3,5):penalty+=(np.roll(D,q,1)|np.roll(D,-q,1))*(6-q)*.25
   accum=np.empty_like(penalty);accum[0]=penalty[0]
   for t in range(1,len(M)):
    v=accum[t-1]
    accum[t]=penalty[t]+np.minimum.reduce((v,np.r_[1e10,v[:-1]]+.09,np.r_[v[1:],1e10]+.09))
   z=np.empty(len(M),int);z[-1]=accum[-1].argmin()
   for t in range(len(M)-2,-1,-1):
    lo=max(0,z[t+1]-1);hi=min(b-a,z[t+1]+2)
    z[t]=lo+np.argmin(accum[t,lo:hi]+.09*abs(np.arange(lo,hi)-z[t+1]))
   edges[i]=z+a
   loss=int(M[np.arange(len(M)),z+a].sum())
   if loss>3:print('inspect',k,j,i,loss)
  for i in range(nc):
   yy,xx=np.where(M)
   good=(xx>=edges[i][yy])&(xx<edges[i+1][yy])
   xx=xx[good];yy=yy[good]+y0
   def points(e):
    changepoints=np.where(np.diff(e)!=0)[0]
    ix=np.unique(np.r_[0,changepoints,changepoints+1,len(e)-1])
    return list(zip(e[ix].tolist(),(ix+y0).tolist()))
   data.append((str(f.with_suffix('.jpg')),w,h,points(edges[i])+points(edges[i+1])[::-1],(float(xx.min()),float(yy.min()),float(xx.max()),float(yy.max()))))
 return data
def place(c,a,x,y,W,H,align='center',s=None):
 path,w,h,poly,(x0,y0,x1,y1)=a
 z=min(W/(x1-x0+4),H/(y1-y0+4)) if s is None else s
 left=x+W/2-z*(x1+x0)/2;top=y+H*.5+z*(y0+y1)/2 if align=='center' else y+z*y1
 c.saveState();p=c.beginPath()
 for j,(u,v) in enumerate(poly):
  (p.moveTo if j==0 else p.lineTo)(left+u*z,top-v*z)
 p.close();c.clipPath(p,stroke=0)
 c.drawImage(path,left,top-z*h,w*z,h*z)
 c.restoreState()
def init():
 f=root/'src/fonts'
 for key,path in [('Roman','lora/Lora_400Regular'),('Ital','lora/Lora_400Regular_Italic'),('Bold','manrope/Manrope_700Bold'),('Body','manrope/Manrope_400Regular')]:
  fm.registerFont(TTFont(key,str(f/(path+'.ttf'))))
ink='#19293A';red='#A5462E';slate='#445968';line='#D6CCBD'
def txt(c,x,y,s,font='Body',sz=14,cl=ink,align='left',spacing=0):
 c.setFillColor(HexColor(cl))
 l=fm.stringWidth(s,font,sz)+max(0,len(s)-1)*spacing
 if align=='right':x-=l
 if align=='center':x-=l*.5
 t=c.beginText(x,y);t.setFont(font,sz);t.setCharSpace(spacing);t.textOut(s);t.setCharSpace(0);c.drawText(t)
def bar(c,x,y,x2,color=line,sz=.85):
 c.setLineWidth(sz);c.setStrokeColor(HexColor(color));c.line(x,y,x2,y)
def label(c,x,y,s,cl=slate,align='left'):
 txt(c,x,y,s.upper(),'Bold',11.8,cl,align,1.25)
def copy(c,x,y,s,width):
 sz=15.4
 while len(simpleSplit(s,'Body',sz,width))>5:sz-=.25
 for i,t in enumerate(simpleSplit(s,'Body',sz,width)):txt(c,x,y-i*(sz+5),t,'Body',sz,ink)
def unit(r):
 if r in ('krishna','shiva'):return '178.3 cm' if r=='krishna' else '179.6 cm'
 return str(spec[r]['target_height_cm'])+' cm'
def sheet(c,r):
 idx=roles.index(r)+1;num=f'{idx:02}';i,j=lookup(r);n=len(boards[i])
 desc,pal,face,cloth=content[r]
 c.bookmarkPage(r);c.addOutlineEntry(num+'   '+name(r),r,0,False)
 front=analyze(str(i))[j];back=analyze('b'+str(i))[j]
 heads=analyze('f'+str(i))
 for k in range(3):place(c,heads[k*n+j],43+260*k,62,220,236,'bottom')
 for k,a in enumerate([front,back]):
  if r=='chinni':place(c,a,24+248*k,375,248,558,'center')
  else:place(c,a,32+244*k,389,230,545,'bottom')
 bar(c,36,1020,806,ink,1.8)
 label(c,36,1033,'Arkies     /     Adrishya Agni',red)
 label(c,806,1033,'Character design     '+num+'   /   38',ink,'right')
 title=name(r);txt(c,36,956,title,'Roman',45 if len(title)<20 else 39,ink)
 txt(c,805,960,desc,'Ital',19,red,'right')
 for k,s in enumerate(['Costume','Back']):label(c,146+244*k,361,s,slate,'center')
 x=550
 label(c,x,904,'Stature' if idx<=2 else 'Target height',red)
 txt(c,x,857,unit(r),'Roman',34)
 bar(c,x,835,805)
 label(c,x,807,'Features',red)
 copy(c,x,781,face,256)
 label(c,x,656,'Silhouette',red)
 copy(c,x,630,cloth,256)
 label(c,x,492,'Colour keys',red)
 for z,p in enumerate(pal.split()):
  U=x+z*88;c.setFillColor(HexColor('#'+p));c.rect(U,431,78,42,fill=1,stroke=0);txt(c,U+39,412,'#'+p.upper(),'Bold',12,slate,'center')
 bar(c,36,337,806)
 for k,s in enumerate(['Front','Profile','Expression']):label(c,153+260*k,32,s,red,'center')
 c.showPage()
def main():
 init()
 with ThreadPoolExecutor(3) as t:list(t.map(encode,list(Path('concepts').glob('*.png'))))
 rr=sys.argv[1:] or roles
 f='test/sample.pdf' if len(rr)!=38 else 'output/Adrishya_Agni_Concept_Sheets.pdf'
 c=Canvas(f,pagesize=(842,1070),pageCompression=1)
 c.setTitle('Adrishya Agni  /  Character design sheets');c.setAuthor('ARKIES Animation Studio')
 for r in rr:sheet(c,r)
 c.save();print(f,len(rr))
if __name__=='__main__':main()
