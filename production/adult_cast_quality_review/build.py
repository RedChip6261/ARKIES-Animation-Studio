"""ARKIES native adult role modeling. Independent role-specific meridian sculpt,
CC0 MakeHuman connected lower body, quad wardrobe and sculpted facial features.
Uses existing ARKIES C++ raster only for review; geometry exported as native mesh."""
import os, sys, json, math, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=ROOT
sys.path.insert(0,str(BASE/'raster/src'))
from form import *
from collections import defaultdict
from scipy.spatial import cKDTree
DATA=BASE/'data'
PROFILES={v['id']:v for v in json.load(open(BASE/'profiles.json'))}
BIBLE={v['id']:v for v in json.load(open(BASE/'CHARACTER_BIBLE.json'))['characters']}
# Eye / brow / lips / jaw / forehead / beard / hair directional art notes are role authored, not automatic recolors.
DIRECT={
 'dronavarma':dict(age=.83,muscle=.36,weight=.55,shape=(.985,1.13,.96,1.22),eye=.88,slant=.18,stare=-.62,beard='moustache',hair='silver_crop',robe='overlap',hairline=0.67,stance=.06,details='wide chest, compact square jaw, high set stern eyes, receding swept silver hair, close moustache, grey structured crossed robe'),
 'devadatta':dict(age=.40,muscle=.74,weight=.13,shape=(1.04,1.11,.98,1.13),eye=.90,slant=.12,stare=-.15,beard='warrior',hair='warrior',robe='cloak',hairline=.63,stance=.10,details='broad warrior face, less round chin, swept-back dark long hair, dense cropped beard, layered blue-black cloak'),
 'guru':dict(age=.55,muscle=.22,weight=.34,shape=(.96,.96,.92,1.07),eye=.89,slant=-.10,stare=.16,beard='moustache',hair='teacher',robe='teacher',hairline=.73,stance=.04,details='gentle measured brow, rounded jaw and soft middle, modest cotton shawl and dhoti, small topknot and neat moustache'),
 'king':dict(age=.73,muscle=.53,weight=.45,shape=(1.09,1.17,1.02,1.1),eye=.78,slant=.08,stare=-.32,beard='royal',hair='royal',robe='royal',hairline=.73,stance=.08,details='wide confident mature face, heavier lids, groomed broad beard, layered red-gold garments and royal crown'),
 'kalanemi':dict(age=.66,muscle=.15,weight=-.48,shape=(.90,.81,.98,1.22),eye=.73,slant=-.05,stare=-.68,beard='none',hair='bald',robe='hollow',hairline=.95,stance=.055,details='tall gaunt, narrow long skeletal face, ash-gray eyes, pronounced brow, bare scalp and black iron crown, closed dark chest motif in dried-red robe'),
 'gatekeeper':dict(age=.57,muscle=.48,weight=.24,shape=(1.07,1.08,.93,1.07),eye=.80,slant=.10,stare=-.3,beard='moustache',hair='gate',robe='keeper',hairline=.80,stance=.075,details='strong square torso and nose, shaved crown with temples, plain institutional robe with staff slot'),
 'wind_master':dict(age=.72,muscle=.18,weight=-.18,shape=(.92,.90,1.04,1.04),eye=.86,slant=-.11,stare=.12,beard='short',hair='wind',robe='wind',hairline=.74,stance=.055,details='slender older master, silver temples, contemplative open eyes, long tied wind streamers, pale layered coat'),
 'guard':dict(age=.28,muscle=.87,weight=.18,shape=(1.13,1.14,.95,1.08),eye=.75,slant=.10,stare=-.34,beard='stubble',hair='wrap',robe='guard',hairline=.65,stance=.13,details='heavy shoulder guard, square strong jaw, low helix and head cloth, quilted tunic and handloom under-robe'),
 'spy':dict(age=.20,muscle=.12,weight=-.29,shape=(.89,.77,.93,1.26),eye=.99,slant=.22,stare=-.1,beard='none',hair='hood',robe='travel',hairline=.68,stance=.04,details='narrow young adult face, asymmetrically alert eyes, dark travel hood and muted coat; nonvillain casting'),
 'scribe':dict(age=.36,muscle=.08,weight=-.33,shape=(.92,.76,1.05,.98),eye=.92,slant=-.16,stare=.04,beard='thin',hair='part',robe='scribe',hairline=.68,stance=.03,details='slim thoughtful clerk, high forehead, slim lower jaw and precise hair part, simple long sleeves and document pouch'),
 'delegate':dict(age=.62,muscle=.27,weight=.68,shape=(1.12,.94,.91,1.04),eye=.78,slant=.02,stare=-.08,beard='moustache',hair='turban',robe='delegate',hairline=.65,stance=.09,details='full dignified face, skeptical lifted brow, wrapped ceremonial turban and wide embroidered lapel'),
 'boatman':dict(age=.39,muscle=.8,weight=.25,shape=(1.02,1.08,1.03,1.10),eye=.89,slant=-.07,stare=.42,beard='short',hair='band',robe='boatman',hairline=.61,stance=.13,details='strong sun-browned forearms, warm working smile, tied headband, cropped dhoti and sleeveless work vest'),
 'announcer':dict(age=.33,muscle=.32,weight=.43,shape=(1.05,.90,.88,.93),eye=1.02,slant=-.02,stare=.52,beard='thin',hair='wave',robe='festival',hairline=.61,stance=.09,details='bright raised expressive brows, short energetic wave, lively orange-red festival vest, open smiling face')
}
def hexrgb(h):return rgb(h.lstrip('#'))
def color_lerp(a,b,t):
 a=hexrgb(a) if isinstance(a,str) else np.array(a,float);b=hexrgb(b) if isinstance(b,str) else np.array(b,float)
 return mix(a,b,np.asarray(t)[...,None])
def finite(a):return np.isfinite(a).all()
class Asset:
 def __init__(self):self.sections=[];self.joints={}
 def add(self,name,p,faces,c,kind=1,bind='head'):
  p=np.asarray(p,float).reshape(-1,3)
  c=hexrgb(c) if isinstance(c,str)else np.asarray(c)
  c=np.broadcast_to(c.reshape(-1,3),p.shape).copy().clip(0,1)
  faces=np.asarray(faces,int)
  assert finite(p) and finite(c) and faces.max()<len(p) and faces.min()>=0
  self.sections.append((name,p,faces,c,kind,bind))
 def grid(self,name,q,c,kind=1,wrap=True,back=False,bind='head',full=False):
  m,n,_=q.shape; idx=np.arange(m*n).reshape(m,n)
  b=np.roll(idx,-1,axis=1);d=np.roll(idx,-1,axis=0);cc=np.roll(b,-1,axis=0)
  f=np.stack([idx,b,cc,d],axis=-1)
  if not full:f=f[:-1]
  if not wrap:f=f[:,:-1]
  f=f.reshape(-1,4)
  if back:f=f[:,::-1]
  self.add(name,q.reshape(-1,3),f,np.asarray(c).reshape(-1,3)if not isinstance(c,str) else c,kind,bind)
 def tube(self,name,p,w,c,kind=1,n=9,normal=(0,-1,0),flatten=1.,loop=False,bind='head'):
  p=np.array(p);tangent=unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))if loop else unit(np.gradient(p,axis=0))
  normal=np.asarray(normal);q0=np.cross(tangent,normal);bad=np.linalg.norm(q0,axis=-1)<1e-5;q0[bad]=np.cross(tangent[bad],[1,0,0])
  b=unit(q0);a=unit(np.cross(b,tangent));t=wheel(n)[None,:,None];r=np.asarray(w).reshape(-1,1,1)
  q=p[:,None]+r*(b[:,None]*sin(t)+a[:,None]*cos(t)*flatten)
  if not isinstance(c,str):c=np.broadcast_to(np.asarray(c).reshape(-1,1,3),q.shape).copy()
  self.grid(name,q,c,kind,True,False,bind,loop)
 def ellipsoid(self,name,center,scale,c,kind=1,n=48,m=23,bind='head',rot=None):
  a=wheel(n)[None,:];b=np.linspace(-pi/2+.025,pi/2-.025,m)[:,None]
  q=v(cos(b)*sin(a),-cos(b)*cos(a),sin(b))*scale
  if rot is not None:q=q@rot.T
  self.grid(name,q+np.asarray(center),c,kind,True,False,bind)
 def raster(self):
  M=Mesh()
  for name,p,f,c,k,b in self.sections:
   M.section(name,b)
   t=f if f.shape[1]==3 else np.stack([f[:,[0,1,2]],f[:,[0,2,3]]],axis=1).reshape(-1,3)
   M.add(p,t,c,k)
  return M.join()
 def save(self,path):
  packet={};meta=[]
  for i,(name,p,f,c,k,b) in enumerate(self.sections):
   packet[f'p{i}']=p.astype('f');packet[f'f{i}']=f.astype('i');packet[f'c{i}']=c.astype('f');meta.append([name,i,k,b])
  packet['meta']=np.array(json.dumps(meta));packet['joints']=np.array(json.dumps({k:list(v) for k,v in self.joints.items()}))
  np.savez_compressed(path,**packet)
def raw_body(P,D):
 path=DATA/'base.obj';vp=[];groups=defaultdict(list);g=''
 for l in path.read_text().splitlines():
  a=l.split()
  if not a:continue
  if a[0]=='v':vp.append(tuple(map(float,a[1:4])))
  elif a[0]=='g':g=a[1]
  elif a[0]=='f':groups[g].append([int(x.split('/')[0])-1 for x in a[1:]])
 p=np.array(vp);age=D['age'];mus=D['muscle'];weight=D['weight']
 morph={'asian-male-young.target':.60*(1-age),'caucasian-male-young.target':.4*(1-age),'asian-male-old.target':.6*age,'caucasian-male-old.target':.4*age,
 'universal-male-young-maxmuscle-averageweight.target':mus*.8,'universal-male-young-minmuscle-averageweight.target':max(0,.35-mus)*.8,'universal-male-young-averagemuscle-maxweight.target':max(0,weight)*.65}
 for file,w in morph.items():
  for l in (DATA/file).read_text().splitlines():
   a=l.split()
   if len(a)==4 and a[0].isdigit():p[int(a[0])]+=w*np.array(list(map(float,a[1:])))
 ids=np.array(sorted(set(j for f in groups['body'] for j in f)))
 y=p[ids,1];H=P['anatomy']['heightM'];s=H/(y.max()-y.min());p=np.column_stack([p[:,0]*s,-p[:,2]*s,(p[:,1]-y.min())*s])
 # Body proportion edit with smooth axial bands. Preserve digits and unique anatomical morphs.
 z=p[:,2]/H;shoulder_target=P['anatomy']['torso']['shoulderWidthM']
 j0={g[6:]:p[list(set(i for f in fs for i in f))].mean(0) for g,fs in groups.items() if g.startswith('joint-')}
 scaleX=shoulder_target/max(1e-5,2*abs(j0['l-shoulder'][0]))
 p[:,0]*=1+(scaleX-1)*(.92*ga(z,.77,.22)+.3*ga(z,.48,.12))
 if weight<0:p[:,1]*=1+.17*weight*ga(z,.60,.19)
 # pose into a relaxed anatomically balanced arm stance using two joint chains;
 # calculate old and new joint locations, transforms per segment, blend around elbow/shoulder.
 joints={g[6:]:p[list(set(i for f in fs for i in f))].mean(0) for g,fs in groups.items() if g.startswith('joint-')}
 rest=p.copy()
 for side in ['l','r']:
  sign=1 if side=='l' else -1
  sh=joints[f'{side}-shoulder'];el=joints[f'{side}-elbow'];wr=joints[f'{side}-hand']
  # body axes symmetric, natural bent elbow slightly forward.
  d1=el-sh;d2=wr-el;R1=rotation(d1,[sign*(.085+D['stance']*.30),.012,-.29]);ne=sh+R1@d1
  R2=rotation(R1@d2,[sign*(.013+D['stance']*.22),-.047,-.24])@R1
  nw=ne+R2@d2
  q=p.copy();dp=p-sh;u=dp@unit(d1);arm_mask=sm(abs(sh[0])*.84,abs(sh[0])+abs(d1[0])*.53,sign*p[:,0])*sm(sh[2]-.42,sh[2]-.12,p[:,2])
  # arm mask is limited to upper body; avoid accidental side-body influence.
  arm_mask=np.maximum(arm_mask,sm(abs(sh[0])+abs(d1[0])*.7,abs(el[0])*.97,sign*p[:,0])*sm(sh[2]-.6,sh[2]-.45,p[:,2]))
  arm_mask=np.maximum(arm_mask,sm(abs(el[0]),abs(el[0])+.07,sign*p[:,0]))
  b=sm(np.linalg.norm(d1)-.065,np.linalg.norm(d1)+.065,u)
  q1=(p-sh)@R1.T+sh;q2=(p-el)@R2.T+ne;q=mix(q1,q2,b[:,None])
  p=mix(p,q,arm_mask[:,None])
  for key in list(joints):
   if key.startswith(side+'-') and any(k in key for k in ['shoulder','elbow','hand','finger']):
    pt=joints[key];u=(pt-sh)@unit(d1)
    if 'shoulder' in key:joints[key]=sh
    elif 'elbow' in key:joints[key]=ne
    else:joints[key]=(pt-el)@R2.T+ne
 # make foot stance less wide from neutral MakeHuman by a smooth axial scale
 low=sm(.51,.19,p[:,2]/H); p[:,0]*=1-(.42-.75*D['stance'])*low
 for k,pt in joints.items():
  low=sm(.51,.19,pt[2]/H);pt[0]*=1-(.42-.75*D['stance'])*low
 return p,groups,ids,joints,H,rest

class Head:
 def __init__(self,A,P,D,H,neck):
  self.A=A;self.P=P;self.D=D;self.skin=hexrgb(P['design']['skin']);self.dark=color_lerp(self.skin,[.25,.10,.08],.5);self.light=color_lerp(self.skin,[1,.70,.42],.4)
  self.hair=hexrgb(P['design']['hairc']);self.faceLen=P['anatomy']['skull']['lengthM'];self.z0=H-self.faceLen;self.y0=neck[1]-.040
  # male skull actual meridians: width, contour origin, front and posterior depths;
  # separate temple, mandibular and cranial controls with role-specific variables.
  c=np.array([[0,14,42,56,30],[4,27,36,66,15],[10,39,27,73,-1],[18,50,18,74,-18],[28,61,10,74,-37],[40,69,3,73,-56],[52,75,-2,75,-70],[68,79,-3,77,-83],[83,80,-3,76,-91],[98,78,-3,74,-96],[114,79,-4,76,-98],[132,81,-4,80,-99],[153,81,-5,80,-97],[173,78,-6,69,-88],[190,67,-7,51,-74],[204,53,-9,36,-62],[216,29,-10,18,-46],[224.4,.8,-11,-10,-12]])
  wh,jaw,fore,nose=D['shape'];wscale=P['anatomy']['skull']['widthM']/.160
  c[:,1]*=wh*wscale*(1+(jaw-1)*ga(c[:,0],32,51)+(fore-1)*ga(c[:,0],155,65))
  c[:,2:]*=P['anatomy']['skull']['depthM']/.195
  self.section=PchipInterpolator(c[:,0],c[:,1:],axis=0)
  self.nose=nose;self.width=wh*wscale
 def pt(self,x,y,d):return v(.001*x,self.y0-.001*d,self.z0+y*self.faceLen/224.4)
 def dome(self,x,y):
  D=self.D;age=D['age'];a=abs(x);r,o,f,b=np.moveaxis(self.section(y),-1,0)
  dd=o+(f-o)*(1-(x/np.maximum(r,1))**2).clip(0,1)**(.42+.1*sm(140,203,y))
  # pronounced cheekbones; age and gauntness create hollow under-eye transition.
  dd+=5.4*ga(a,38*self.width,21)*ga(y,73,19)-3.3*(age+.23)*ga(a,45*self.width,18)*ga(y,48,15)
  dd+=4.7*ga(a,29*self.width,21)*ga(y,119,10)-6.2*ga(a,37*self.width,22)*ga(y,99,14)
  dd+=self.nose*(11.4*ga(a,0,8.9)*ga(y,92,24)+17.4*ga(a,0,10.5)*ga(y,70,10)+6.1*ga(a,13,6.1)*ga(y,65.5,5.8))
  dd+=2.5*ga(a,0,18)*ga(y,37,13)+4.0*ga(a,0,19)*ga(y,13,8)-1.8*ga(a,0,3)*ga(y,52,6)
  return dd
 def at(self,x,y,depth=0):return self.pt(x,y,self.dome(x,y)+depth)
 def shade(self,base,b,t):return base+(np.asarray(b)-base)*np.asarray(t)[...,None]
 def rail(self,n,x,y,r,c,dep=1,kind=3):self.A.tube(n,self.at(x,y,dep),np.maximum(r,.012)*.001,c,kind,n=7)
 def patch(self,n,x,top,bot,col,depth,kind=3,rows=8,back=False):
  b=lin(rows)[:,None]; y=bot*(1-b)+top*b;dep=depth(b)if callable(depth)else depth
  self.A.grid(n,self.at(x,y,dep),col,kind,False,back)
 def build(self):
  A=self.A;D=self.D;age=D['age'];s=D['stare']
  y=np.linspace(0,224.4,115)[:,None];az=wheel(156)[None,:]
  r,o,f,b=np.moveaxis(self.section(y),-1,0);x=r*sin(az);fr=cos(az);dd=np.where(fr>0,self.dome(x,y),o+(o-b)*fr)
  p=self.pt(x,y,dd)
  base=color_lerp(self.dark,self.skin,.45+.55*sm(-.5,.8,fr)+0*x)
  for target,w in [(self.light,.27*ga(abs(x),19,32)*ga(y,117,62)),(self.dark,.22*ga(abs(x),35,22)*ga(y,97,9)),(self.dark,.16*ga(abs(x),48,19)*ga(y,48,18)),(self.light,.4*ga(abs(x),0,5.8)*ga(y,90,19)),(self.dark,.20*ga(abs(x),0,12)*ga(y,30,3))]:
   base=self.shade(base,target,w*sm(0,.68,fr))
  A.grid('Head · independent male meridian sculpt',p,base,1)
  t=lin(46);h=sin(pi*t)**.6
  # upper and lower lip / mouth line; no painted decal
  x=(2*t-1)*(20.8+1.3*D['shape'][1]);u=40.+(s*4.3+1.0)*(2*t-1)**2+.9*h
  self.patch('Upper lip',x,u+(2.15+.6*ga(abs(2*t-1),.27,.2))*h,u,color_lerp(self.skin,[.38,.12,.09],.51),lambda b:.72+1.15*sin(b*pi*.88)*h,1)
  self.patch('Lower lip',x,u,u-3.5*h,color_lerp(self.skin,[.78,.34,.26],.34),lambda b:.8+1.82*sin(b*pi*.93)*h,1)
  self.rail('Mouth expression seam',x,u-.1,.40*h,'59312c',1.70*h+.75)
  # nose ala shape and nostril rails separated by positive depth
  for sign in [-1,1]:
   self.rail('Nostril '+str(sign),sign*(4.7+9.2*t)*D['shape'][3],61.5+1.7*sin(pi*t),.92*h,'5b302a',.78)
   self.rail('Nose reflective edge '+str(sign),sign*(14+2.1*sin(pi*t)),69-8*t,.45*h,color_lerp(self.skin,self.dark,.28),.42,1)
  self.rail('Nose bridge highlight',-2+4*t,73+2.1*sin(pi*t),.62*h,self.light,1.1,1)
  if age>.35:
   for j in range(2 if age<.6 else 3):
    x=(2*t-1)*(33+4*j)*self.width;y=138+5*j+.0026*x*x-.3*sin(t*8)
    self.rail('Forehead crease '+str(j),x,y,.30*h*age*1.45,color_lerp(self.skin,self.dark,.78),.79,1)
    self.rail('Forehead reflected skin '+str(j),x,y+.72,.18*h,self.light,.33,1)
   for sign in [-1,1]:
    x=sign*(15+12*t);y=63-32*t
    self.rail('Nasolabial fold '+str(sign),x,y,.6*h*age,color_lerp(self.skin,self.dark,.71),.48,1)
    self.rail('Nasolabial highlight '+str(sign),x+sign*1.3,y+.5,.41*h*age,self.light,.35,1)
  for side in [-1,1]:self.eye(side)
  self.ears()
  self.beard()
  self.groom()
 def eye(self,side):
  A=self.A;D=self.D;t=lin(86);h=sin(pi*t);arc=lin(31)[:,None];s=D['stare'];eye=D['eye'];span=40.2*self.width;x=side*(14.1*self.width+span*t)
  y0=99.1+(3.9*D['slant']+max(0,-s)*4.5)*(t-.5)
  lo=y0-4.35*h*eye+.65*s*h;hi=y0+(12.7-2.45*max(0,-s))*eye*h**.81+1.2*sin(2*pi*t)
  y=lo*(1-arc)+hi*arc
  depth=.70+1.8*h+3.4*sin(pi*arc)**.9*h
  p=self.at(x,y,depth)
  center=34.1*self.width;dx=abs(x)-center;dz=y-(101.3+.9*s)
  r=np.hypot(dx,dz);ir=8.6*eye+1.0
  scl=color_lerp('d5b6a3','fff1df',sm(.95,.5,arc)+0*x)
  irislo='b16d35' if self.P['id']!='kalanemi' else '9a9b94'
  ic=color_lerp('3b2830',irislo,sm(4.0,-6.5,dz))
  ic=self.shade(ic,[.12,.077,.10],sm(ir-.7,ir+.1,r))
  ic=self.shade(ic,[.065,.040,.065],sm(ir*.58,ir*.46,r))
  ic=self.shade(ic,[.91,.72,.43],ga(r,ir*.73,.56)*sm(1,-7,dz)*.66)
  c=scl+(ic-scl)*sm(ir+.35,ir-.40,r)[...,None]
  c=self.shade(c,[1,.98,.93],sm(2.25,1.4,np.hypot(dx*side+2.8,dz-2.9)))
  c=self.shade(c,[1,.85,.65],sm(1.1,.62,np.hypot(dx*side-2.6,dz+3.8)))
  A.grid('Convex gaze '+str(side),p,c,3,False,side<0)
  taper=h**.55
  self.patch('Upper sculpted hood '+str(side),x,hi+(3.3+1.8*D['age'])*taper,hi-.03,color_lerp(self.skin,self.dark,.27),lambda a:.92+(1-a)*h*2.8,1,7)
  self.patch('Defined lash edge '+str(side),x,hi+(1.9*taper+.55*t)*taper**.3,hi-.6*taper,'2e2025',lambda a:1.1+4*h,3,5)
  self.rail('Lower eyelid '+str(side),x,lo+.01,.62*taper,'60332f',1.17+2.5*h,3)
  self.rail('Eye skin reflect '+str(side),x,lo-1.35,.52*taper,self.light,.78+1.55*h,1)
  if D['age']>.4:
   self.rail('Age lower socket '+str(side),x,lo-3.2*taper,.34*taper,color_lerp(self.skin,self.dark,.51),.5,1)
  # brows with role-specific tension
  x=side*(14.0*self.width+46*self.width*t)
  y=116.0+1.5*cos(pi*t)+3.0*sin(pi*t)+s*1.9*sin(pi*t)+(-3.2-16.6*s)*t
  wide=(2.7+1.65*taper-1.45*t)*sm(1,.78,t)**.5*sm(0,.11,t)**.55
  brow=color_lerp(self.hair,[.10,.07,.07],.62 if D['hair'] in ['royal','silver_crop','wind'] else .30)
  self.patch('Sculpted brow '+str(side),x,y+wide,y-wide,brow,1.15,1)
  for i in range(2):self.rail('Brow striation '+str(side)+' '+str(i),x,y+wide*(.45-.8*i),.20*taper,color_lerp(brow,[.45,.40,.34],.14),1.5,1)
 def ears(self):
  A=self.A
  for side in [-1,1]:
   a=wheel(36)[None,:];u=lin(13)[:,None];w=self.width
   x=side*(77*w+u*(11.8+1.3*cos(a))*sin(a)+3.5*u*cos(a));y=81+u*22.7*cos(a);d=-4-5.2*cos(a)*u+2*ga(u,.26,.18)+6*ga(u,.76,.21)-6*(u*sin(a))**2
   A.grid('Pinna '+str(side),self.pt(x,y,d),color_lerp(self.dark,self.skin,sm(.44,.76,u)+0*x),1,True,side<0)
   A.ellipsoid('Pinna root '+str(side),self.pt(side*77*w,79,-6),(.011,.009,.023),self.skin,1,n=24,m=16)
   q=spline([(77*w,94,4),(80*w,99,1),(89*w,98,-1),(91*w,86,-2),(88*w,74,-1),(81*w,64,2)],38)
   A.tube('Helix '+str(side),self.pt(q[:,0]*side,q[:,1],q[:,2]),.0016*sin(pi*lin(38))**.6+.00028,self.skin,1)
   q=spline([(78*w,81,2),(82*w,89,3),(86*w,86,3),(81*w,77,4),(82*w,71,3)],29)
   A.tube('Antihelix '+str(side),self.pt(q[:,0]*side,q[:,1],q[:,2]),.00112*sin(pi*lin(29))**.7+.0002,self.light,1)
 def beard(self):
  mode=self.D['beard'];A=self.A
  if mode=='none':return
  c=color_lerp(self.hair,[.19,.14,.13],.08);h=self.width
  # broad moustache shape flowing from philtrum to corner, with tapered fine lines.
  t=lin(60);s=sin(pi*t)
  c=color_lerp(c,[.25,.22,.20],.42) if self.D['hair']=='silver_crop' else c
  for side in [-1,1]:
   x=side*(1.3+23*t)*h;cy=50.5+1.5*sin(pi*t)-5.1*t*t
   w=(2.1 if mode=='thin' else 4.0)*(sin(pi*t)**.45+.15)*(1-.4*t)
   if mode=='stubble':w*=.58
   self.patch('Moustache '+str(side),x,cy+w,cy-w,c,lambda a:1.25+1.8*sin(pi*a)*s,4,9)
   for j in range(4):self.rail('Moustache strands '+str(side)+' '+str(j),x,cy+w*(j/3*1.6-.8),.22*s,color_lerp(c,[.78,.70,.60],.17),2.05+1.8*s,4)
  if mode in ['warrior','royal','short','stubble']:
   # barba volume hugs chin and tracks actual curved facial surface; a tapered neckline.
   a=np.linspace(-1.43,1.43,108)[None,:];u=lin(51)[:,None];ab=abs(a)
   lo=4+21*(ab/1.43)**1.25
   top=30+27*sm(.3,1.36,ab)
   yy=lo+(top-lo)*u
   r,o,f,b=np.moveaxis(self.section(yy),-1,0);xx=r*sin(a)
   bearddepth=(2.4 if mode in ['warrior','royal']else 1.3)*sin(pi*u)**.55*(.87+.13*cos(a*25))
   if mode=='stubble':bearddepth*=.35
   p=self.at(xx,yy,bearddepth+.75)
   shade=.09+.20*sm(.0,1.,u)+.12*(.5+.5*sin(a*34+yy*.22))
   col=color_lerp(c,color_lerp(c,[.8,.7,.6],.25),shade)
   A.grid('Jaw beard sculpt',p,col,4,False)
   for j in range(31):
    az=-1.38+2.76*j/30
    y=lin(32)*(25+20*abs(az))+9+5*abs(az)
    r=self.section(y)[:,0];x=r*sin(az+sin(y*.13+j)*.025)
    A.tube('Jaw beard lock '+str(j),self.at(x,y,2.2 if mode!='stubble' else 1.2),(.00032 if mode!='stubble' else .00019)*sin(pi*lin(32))**.7+.00003,color_lerp(c,[.75,.64,.56],.17 if j%2 else .08),4,n=5,flatten=.8)
 def scalp(self,a,y,thick=2):
  r,o,f,b=np.moveaxis(self.section(np.clip(y,0,224.4)),-1,0)
  x=r*sin(a);cs=cos(a);d=np.where(cs>=0,o+(f-o)*np.maximum(0,cs)**.83,o+(o-b)*cs)
  p=self.pt(x,y,d)
  center=self.pt(0,128,-6)
  normal=unit((p-center)/np.array([.079**2,.096**2,.105**2]))
  return p+normal*np.asarray(thick)[...,None]*.001,normal
 def groom(self):
  A=self.A;D=self.D;mode=D['hair'];c=self.hair
  if mode=='bald':return
  hairline=D['hairline']*224.
  a=wheel(110)[None,:];cs=np.arccos(cos(a))
  if mode=='gate':low=178+16*cos(cs)-42*sm(.55,1.6,cs)
  else:low=PchipInterpolator([0,.5,.92,1.2,1.55,2.2,pi],[hairline+4,hairline-3,hairline-18,112,101,77,61 if mode in ['warrior','wind'] else 77])(cs)
  low+=3.0*sin(a*3+.8)+2.0*cos(a*6+.5)
  y=low+(224.0-low)*lin(61)[:,None]
  p,n=self.scalp(a,y,3.5 if mode in ['silver_crop','teacher','gate'] else 5.5)
  shade=.18+.19*sm(75,220,y)+.08*cos(19*a+4*y/224)+.06*sin(33*a+6*y/224)
  A.grid('Hair cap · fitted scalp shell',p,color_lerp(color_lerp(c,[.07,.055,.075],.50),color_lerp(c,[.88,.81,.72],.14),shade),4)
  # Native sculpted swept hair ribbons, varied angle and thickness. Each connects to crown and follows head.
  for side in [-1,1]:
   for j in range(11):
    u=lin(60);start=hairline+7*j;start=np.clip(start,123,222.9);end=81+2.48*j
    theta=-.28+side*(-.055+.075*sin(j*1.6)+3.28*u**.86)
    # lifted roots and sweep follow temporals; only short hair avoids rear dangling locks.
    y=start+(end-start)*sm(.27,1,u)+(15+4*sin(j*1.8))*sin(pi*u)*(1-j/18);y=np.minimum(y,223.3)
    theta+=side*.052*sin(5*u+j)*sin(pi*u)
    path,norm=self.scalp(theta,y,4.5+2.7*sin(pi*u))
    tang=unit(np.gradient(path,axis=0));b=unit(np.cross(norm,tang));n=unit(np.cross(tang,b))
    cross=lin(12)[:,None]*2-1; taper=(.20+.85*sin(pi*u)**.46)*(1-.38*u)
    rad=(.0105 if mode in ['silver_crop','gate','teacher','part']else .0112)*taper
    prof=np.maximum(0,1-cross*cross)**.62;ridge=prof*(.0041 if mode in ['silver_crop','gate','part']else .0048)
    q=path[None]+(cross*rad)[...,None]*b[None]+ridge[...,None]*n[None]
    col=color_lerp(color_lerp(c,[.09,.07,.09],.34),color_lerp(c,[.91,.86,.77],.33),.17+.63*prof*(.85+.15*cos(j+u*8)))
    A.grid('Sculpted swept hair '+str(side)+' '+str(j),q,col,4,False,True)
    for k in range(2):
     shift=(-.47+.94*k)*rad;p2=path+shift[:,None]*b+n*(.0041 if mode in ['silver_crop','gate','part'] else .0048)
     A.tube('Hair filament '+str(side)+' '+str(j)+' '+str(k),p2,.00017*taper+.00002,color_lerp(c,[.94,.88,.80],.28 if mode in ['silver_crop','wind'] else .12),4,n=5)
  # Staggered crown and nape sections prevent bare-looking rear scalp.
  for j,az in enumerate(np.linspace(1.40,4.88,15)):
   u=lin(57);y=np.minimum(222.5,218.5-141*u**1.05+5*sin(j*.8));aa=az+(.48*sin(pi*u))+.12*sin(u*5+j)
   path,norm=self.scalp(aa,y,3.9+2.8*sin(pi*u))
   tang=unit(np.gradient(path,axis=0));b=unit(np.cross(norm,tang));n=unit(np.cross(tang,b))
   cross=lin(15)[:,None]*2-1;taper=(.20+.80*sin(pi*u)**.54)*(1-.34*u)
   rad=.0085*taper
   prof=np.maximum(0,1-cross*cross)**.65;ridge=prof*.0038
   Q=path[None]+(cross*rad)[...,None]*b[None]+ridge[...,None]*n[None]
   col=color_lerp(color_lerp(c,[.09,.07,.09],.34),color_lerp(c,[.86,.81,.74],.33),.15+.64*prof*(.88+.12*cos(j+u*8)))
   A.grid('Crown to nape sculpted hair '+str(j),Q,col,4,False,True)
  if mode=='teacher':
   ct=self.pt(0,223,-30);A.ellipsoid('Small teacher knot',ct+np.array([0,.018,.013]),[.034,.040,.038],c,4,n=48,m=23)
   for k in range(9):
    u=lin(38);a=wheel(9)[k]+u*1.2;b=pi*(u-.5)
    p=ct+[0,.018,.013]+v(sin(a)*cos(b),cos(a)*cos(b),sin(b))*[.033,.039,.037]
    A.tube('Teacher knot lock '+str(k),p,.0035*sin(pi*u)**.45+.0006,color_lerp(c,[.55,.47,.4],.16),4,n=9)
def cropped_body(A,points,groups,P,D,head,joints,H):
 fs=np.array(groups['body'],int)
 p=points
 threshold=head.z0-.008+.31*(p[:,1]+.06)
 keep=p[:,2]<threshold
 fs=fs[keep[fs].all(1)]
 ids,inv=np.unique(fs.ravel(),return_inverse=True);q=p[ids].copy();f=inv.reshape(fs.shape)
 # Find actual upper border, then pair quads continuing skin around the head/neck join.
 e=np.stack([f,np.roll(f,-1,axis=1)],axis=-1).reshape(-1,2);keys=np.sort(e,axis=1)
 _,ix,c=np.unique(keys,axis=0,return_index=True,return_counts=True);ed=e[ix[c==1]]
 ed=ed[(q[ed,2].min(1)>head.z0-.10)]
 ring=np.unique(ed)
 if len(ring):
  aa=np.arctan2(q[ring,0],head.y0-q[ring,1]);orig=q[ring].copy();old=ring
  qr=(P['anatomy']['neck']['widthM']*.43)
  # Neck enters actual face dome, with a compact steep rear taper.
  target=v(qr*sin(aa),head.y0+.036-.047*cos(aa),head.z0+.043-.006*cos(aa))
  for u in lin(9)[1:]:
   new=np.arange(len(q),len(q)+len(ring));q=np.vstack([q,mix(orig,target,u)])
   i,k=np.searchsorted(ring,ed).T
   f=np.vstack([f,np.stack([old[k],old[i],new[i],new[k]],axis=1)]);old=new
 skin=hexrgb(P['design']['skin']);x,y,z=q.T
 shade=.14*ga(z,head.z0,.10)*sm(.06,.02,y)
 col=color_lerp(skin,color_lerp(skin,[.32,.15,.10],.47),shade)
 A.add('Connected CC0 body, hands and continued neck',q,f,col,1,'body')

def garment(A,P,D,H,pts,joints,he,allp,groups,rest):
 col1,col2,col3=P['design']['colors'];primary=hexrgb(col1);secondary=hexrgb(col2);accent=hexrgb(col3)
 role=P['id'];mode=D['robe'];skin=hexrgb(P['design']['skin'])
 hip=joints['pelvis'][2];neck=joints['neck'][2];sh=joints['l-shoulder'];ey=he.y0
 top=neck-.022;waist=hip+.11
 robe=mode in ['overlap','royal','hollow','keeper','delegate','wind','scribe','travel','cloak']
 hem=.125 if robe else .34
 top=neck-.022
 if mode in ['boatman','festival']:hem=.37
 # upper torso follows actual morph envelope. Cross-sectional sample with analytic body extrema, smoothed.
 zanchors=np.array([waist-.06,waist+.015,waist+.105,waist+.18,top-.18,top-.115,top-.055,top-.018,top])
 zanchors=np.maximum.accumulate(zanchors+np.arange(len(zanchors))*.00001)
 zw=np.array([max(zanchors[0],hem),waist-.20,waist-.11,waist-.03,waist+.03,waist+.10,waist+.18,top-.12,top-.065,top-.018,top])
 zw=np.unique(np.sort(zw))
 torso_width=P['anatomy']['torso']['shoulderWidthM']; waistw=P['anatomy']['torso']['waistWidthM']; chdepth=P['anatomy']['torso']['chestDepthM']; hipw=P['anatomy']['torso']['hipWidthM']
 # robust cross-section select central torso vertices, not the arm chains
 rest_body=rest[np.array(sorted(set(i for f in groups['body'] for i in f)))]
 zup=np.linspace(waist-.035,top,48)
 radii=[];cy=[]
 for z in zup:
  # Don't capture posed arms, and allow a little overlap at shoulder seam.
  limit=(torso_width*.54 if z>top-.12 else max(waistw*.68,torso_width*.47))
  q=pts[(abs(pts[:,2]-z)<.025)&(abs(rest_body[:,0])<limit)]
  if len(q)<15:q=pts[(abs(pts[:,2]-z)<.045)&(abs(rest_body[:,0])<limit)]
  if len(q):
   rx=max(abs(q[:,0]))+.009;yy=(q[:,1].min()+q[:,1].max())*.5;ry=(q[:,1].max()-q[:,1].min())*.5+.013
  else:rx=waistw*.55;yy=-.015;ry=chdepth*.55
  # neck ring is narrower than shoulder top, anchor naturally above neck.
  if z>top-.045:
   w=sm(top-.045,top,z)
   rx=mix(rx,max(.058,P['anatomy']['neck']['widthM']*.60),w)
   ry=mix(ry,max(.058,P['anatomy']['neck']['widthM']*.61),w)
   yy=mix(yy,joints['neck'][1]-.004,w)
  radii.append([rx,ry]);cy.append(yy)
 radii=np.array(radii);cy=np.array(cy)
 from scipy.ndimage import gaussian_filter1d
 radii=gaussian_filter1d(radii,1.8,axis=0);cy=gaussian_filter1d(cy,1.6)
 up=PchipInterpolator(zup,radii,axis=0);uy=PchipInterpolator(zup,cy)
 def torso_surface(z,a,off=0):
  r=up(np.clip(z,zup[0],zup[-1])); off=np.asarray(off)
  rx,ry=np.moveaxis(r,-1,0);cx=uy(np.clip(z,zup[0],zup[-1]))
  wiggle=.0025*cos(5*a+.4*z/H)+.002*sin(a*10-7*z)
  return v((rx+off+wiggle)*sin(a),cx-(ry+off+wiggle)*cos(a),z+0*a)
 a=wheel(128)[None,:];z=zup[:,None]
 q=torso_surface(z,a)
 # Handloom stripes and overlapping lapel painted by vertex material colors, no pasted edge.
 delta=(.12*cos(a*6+z*3)+.08*sin(11*a-3*z)+.12*ga(z,waist+.20,.1))
 tint=color_lerp(primary,color_lerp(primary,[.19,.13,.14],.29),.17+delta)
 collar=sm(top-.019,top-.004,z)+0*a
 hem_band=sm(waist+.010,waist-.018,z)+0*a
 tint=color_lerp(tint,secondary,np.maximum(collar,hem_band)*.77)
 # Upper garment uses actual continuous skin-derived quad topology; sleeve and shoulder unified.
 fs=np.array(groups['body'],int)
 # exclude upper arm skin beyond sleeve cut in original unposed space.
 ex=np.abs(rest[:,0]);zr=allp[:,2]; yr=allp[:,1]
 shx=np.abs(rest[:,0][np.argmin(np.linalg.norm(allp-sh,axis=1))]); arm_limit={'boatman':.012,'festival':.066,'teacher':.10,'guard':.18}.get(mode,.30)
 rw=abs(rest[list(set(i for f in groups['joint-l-hand'] for i in f))].mean(0)[0]); maxspan=min(rw-.032,torso_width*.53+arm_limit)
 neck_line=top-.035*np.maximum(0,-(yr-joints['neck'][1])/.09)
 torso_mask=(ex<maxspan)&(zr>waist-.03)&(zr<neck_line + .045*sm(torso_width*.25,torso_width*.49,ex))
 # geometry classified by rest coordinates; sleeve can continue below waistband without capturing hands.
 arm_mask=(ex>torso_width*.45)&(ex<maxspan)&(rest[:,2]>waist-.14)&(zr>waist-.18)&(zr<top+.025)
 cloth_mask=torso_mask|arm_mask
 cf=fs[cloth_mask[fs].all(1)];ids,inv=np.unique(cf.ravel(),return_inverse=True);cp=allp[ids].copy();cfaces=inv.reshape(cf.shape)
 # actual normals across the source skin; orient from body topology, not radial capsule approximations.
 full=np.zeros_like(allp);fco=allp[fs];nrm=np.cross(fco[:,1]-fco[:,0],fco[:,2]-fco[:,0])+np.cross(fco[:,2]-fco[:,0],fco[:,3]-fco[:,0])
 for j in range(4):np.add.at(full,fs[:,j],nrm)
 nn=unit(full[ids]);offset=.011+.006*sm(.20,.08,abs(cp[:,0]))+.004*D['weight']
 # layer follows surface, preserves neck and underarm continuous shape.
 cp+=nn*offset[:,None]
 # Extract actual ordered open edges from fitted garment; smooth the ring while maintaining shell gap.
 ce=np.stack([cfaces,np.roll(cfaces,-1,axis=1)],axis=-1).reshape(-1,2); keys=np.sort(ce,axis=1)
 _,ix,cnt=np.unique(keys,axis=0,return_index=True,return_counts=True);be=ce[ix[cnt==1]]
 adj=defaultdict(list)
 for i,j in be:adj[i].append(j);adj[j].append(i)
 for _ in range(5):
  cp2=cp.copy()
  for i,j in adj.items():
   if len(j)==2:cp2[i]=.56*cp[i]+.22*(cp[j[0]]+cp[j[1]])
  cp=cp2
 # boundaries are independently sewn with hem thickness around each connected ring.
 # A controlled inset by local normal avoids visible thin, jagged cloth edge.
 loops=[]; visited=set()
 for first in adj:
  if first in visited or len(adj[first])!=2:continue
  seq=[first];prev=first;cur=adj[first][0]
  for _ in range(len(adj)+2):
   if cur==first:break
   if cur in visited or len(adj[cur])!=2:break
   seq.append(cur);nxt=[x for x in adj[cur] if x!=prev][0];prev,cur=cur,nxt
  if cur==first and len(seq)>6:loops.append(seq);visited.update(seq)
 for k,seq in enumerate(loops):
  path=cp[seq];rad=.0023 if path[:,2].mean()>waist+.10 else .0017
  A.tube('Rolled sewn edge '+str(k),path,rad,secondary,0,n=8,normal=(0,1,0),loop=True,bind='torso')
 c=color_lerp(primary,secondary,.065+.06*sin(cp[:,2]*42+cp[:,0]*16)+.07*ga(cp[:,2],top-.04,.025))
 # Integrated true-surface overlap pattern; not a pasted panel.
 ux=(top-cp[:,2])/(top-waist);center=(-.095+.19*ux)*torso_width/.42
 distance=abs(cp[:,0]-center);front=sm(-.055,-.115,cp[:,1]);lapel=sm(.041,.028,distance)*front*sm(-.07,.05,ux)*sm(1.03,.92,ux)
 if mode not in ['boatman','festival']:c=color_lerp(c,secondary,lapel*.36)
 band=ga(distance,.039,.004)*front*sm(-.07,.05,ux)*sm(1.03,.92,ux)
 if mode not in ['boatman','festival']:c=color_lerp(c,accent,band*.41)
 A.add('Continuous fitted torso and sleeve garment · source quads',cp,cfaces,c,0,'torso')
 # Lower independent sleeve generation deliberately disabled: the continuous garment above already includes sleeves.
 # V opening implied by broad nested fabric overlap. Trim follows radial surface exactly with a small physical gap.
 # For sleeveless roles, no separate shoulder pads; for formal roles, folded diagonal lapel with patterned gold borders.
 if False and mode not in ['boatman','festival']:
  U=lin(75)[:,None];V=lin(25)[None,:]
  z=top-.022-(top-waist-.025)*U
  center=-.69+1.35*U
  a=center+(V-.5)*(.34 if mode in ['scribe','keeper'] else .48)
  z=z+.025*(V-.5)*sin(pi*U)
  q=torso_surface(z,a,.009+.006*sin(pi*V)*sin(pi*U))
  stripe=sm(.01,.06,V)*sm(.99,.94,V)+0*U
  c=color_lerp(secondary,primary,.48+.15*sin(V*pi)+0*U)
  c=color_lerp(c,accent,1-stripe); A.grid('Front continuous robe overlap and border',q,c,0,False,False,'torso')
 # lower wrapped drape has z-separated loops and monotonic axis. Derive radii from leg max envelope, not generic tubes.
 zlo=np.linspace(hem,waist+.018,88)
 rlo=[];ylo=[]
 for z in zlo:
  q=pts[(abs(pts[:,2]-z)<.03)&(abs(rest_body[:,0])<max(.24,hipw*.70))]
  if len(q):rx=max(abs(q[:,0]))+.028;cyy=(q[:,1].max()+q[:,1].min())*.5;ry=(q[:,1].max()-q[:,1].min())*.5+.020
  else:rx=hipw*.55+.035;cyy=-.022;ry=chdepth*.51
  # proper full-width hem, slight flare for ceremony; keep no ballooned rear bulge.
  rx=max(rx,hipw*.54+(.022 if robe else .015)*(1-z/waist));ry=max(ry,chdepth*.51)
  if mode in ['royal','delegate','hollow','cloak']:rx+=.035*(1-sm(hem,waist,z));ry+=.012*(1-sm(hem,waist,z))
  rlo.append([rx,ry]);ylo.append(cyy)
 rlo=gaussian_filter1d(np.array(rlo),2.4,axis=0);ylo=gaussian_filter1d(np.array(ylo),2.2)
 # waist transition aligns exactly with top ring
 t=sm(waist-.10,waist+.018,zlo)
 rlo=mix(rlo,np.broadcast_to(up(zup[0])+.010,rlo.shape),t[:,None]);ylo=mix(ylo,uy(zup[0]),t)
 # conservative envelope test using actual unposed body labels (never capture the hands in skirt).
 local=pts[(abs(rest_body[:,0])<max(.24,hipw*.74))&(pts[:,2]>=hem-.016)&(pts[:,2]<=waist+.018)]
 for _ in range(3):
  for i,zz in enumerate(zlo):
   q=local[abs(local[:,2]-zz)<.027]
   if len(q):
    norm=np.sqrt((q[:,0]/max(.01,rlo[i,0]-.016))**2+((q[:,1]-ylo[i])/max(.01,rlo[i,1]-.016))**2)
    factor=max(1,float(norm.max())*1.012)
    rlo[i]*=factor
  rlo=gaussian_filter1d(rlo,.8,axis=0)
 z=zlo[:,None];a=wheel(168)[None,:];rx,ry=rlo[:,0,None],rlo[:,1,None];center=ylo[:,None]
 u=(z-hem)/(waist+.018-hem)
 amp=(.006 if mode in ['keeper','scribe','boatman'] else .012)*(1-sm(.84,1,u))
 folds=amp*(.65*cos(12*a+1.3*u)+.35*cos(21*a-2*u)+.24*cos(5*a))
 q=v((rx+folds)*sin(a),center-(ry+folds)*cos(a),z+0*a)
 bottom=color_lerp(primary,secondary,.10 if robe else .53)
 col=color_lerp(bottom,color_lerp(bottom,[.18,.10,.08],.27),.24+.22*cos(12*a+1.3*u)+.11*cos(21*a+u))
 loweredge=sm(.044,.012,z-hem)+0*a
 col=color_lerp(col,accent,loweredge*.72)
 if mode in ['royal','delegate','wind','festival']:
  motif=np.maximum(0,cos(a*20+pi)*(cos((z-hem)*100)))**20
  col=color_lerp(col,accent,.55*motif*(1-loweredge)*sm(hem+.06,hem+.12,z))
 if robe:
  A.grid('Single lower robe circumference · continuous pleats',q,col,0,True,False,'hips')
 else:
  # Distinct paired woven dhoti / work trouser panels with actual per-leg cross sections.
  hem2={'boatman':.40,'guard':.14,'festival':.23,'teacher':.24}.get(mode,.31)
  zleg=np.linspace(hem2,waist-.086,74)
  for side in [-1,1]:
   rx=[];ry=[];cx=[];cy=[]
   for zz in zleg:
    q=pts[(abs(pts[:,2]-zz)<.036)&(side*rest_body[:,0]>.012)&(abs(rest_body[:,0])<.275)]
    if len(q):
     mn=q.min(0);mx=q.max(0);cx.append((mn[0]+mx[0])/2);cy.append((mn[1]+mx[1])/2);rx.append((mx[0]-mn[0])/2+.022);ry.append((mx[1]-mn[1])/2+.023)
    else:cx.append(side*.09);cy.append(-.02);rx.append(.07);ry.append(.073)
   cx=gaussian_filter1d(cx,1.5);cy=gaussian_filter1d(cy,1.5);rx=gaussian_filter1d(rx,1.8);ry=gaussian_filter1d(ry,1.8)
   a=wheel(96)[None,:];z=zleg[:,None];t=lin(len(zleg))[:,None]
   folds=.008*(.5+.5*t)*cos(a*8+3*t)+.004*cos(a*13-4*t)
   R=v(cx[:,None]+(rx[:,None]+folds)*sin(a),cy[:,None]-(ry[:,None]+folds)*cos(a),z+0*a)
   tint=color_lerp(bottom,secondary,.13+.06*cos(a*8+3*t));tint=color_lerp(tint,accent,(ga(t,.06,.025)*.74+0*a))
   A.grid('Cropped independent woven leg panel '+str(side),R,tint,0,True,False,('l' if side>0 else 'r')+'-thigh')
  topz=np.linspace(waist-.23,waist+.018,33)
  zl=PchipInterpolator(zlo,rlo,axis=0)(np.clip(topz,zlo[0],zlo[-1]));cc=PchipInterpolator(zlo,ylo)(np.clip(topz,zlo[0],zlo[-1]))
  a=wheel(144)[None,:];z=topz[:,None];rxx,ryy=zl[:,0,None],zl[:,1,None]
  Q=v((rxx+.003*cos(a*12))*sin(a),cc[:,None]-(ryy+.003*cos(a*12))*cos(a),z+0*a)
  A.grid('Joined waist wrap and seat panel',Q,color_lerp(bottom,secondary,.16+.14*cos(a*12)+0*z),0,True,False,'hips')
 # waistband continuous from actual envelope; no isolated belt object clipping body.
 z=np.linspace(waist-.028,waist+.034,16)[:,None];a=wheel(128)[None,:]
 rr=np.maximum(up(np.clip(z,zup[0],zup[-1])),PchipInterpolator(zlo,rlo,axis=0)(np.clip(z,zlo[0],zlo[-1])))+.015
 rx,ry=rr[:,:,0],rr[:,:,1];cybelt=PchipInterpolator(zlo,ylo)(np.clip(z,zlo[0],zlo[-1]));qq=v((rx+.002*sin(23*a))*sin(a),cybelt-(ry+.002*sin(23*a))*cos(a),z+0*a)
 cols=color_lerp(secondary,accent,.14+.55*sm(.012,.004,abs(z-(waist+.004)))+0*a)
 A.grid('Woven continuous sash',qq,cols,0,True,False,'hips')
 # sleeves follow actual posed joint directions; smooth radial envelope from body vertices near chain.
 if False and mode!='boatman':
  for sgn in [-1,1]:
   side='l' if sgn>0 else 'r';sh=joints[side+'-shoulder'];el=joints[side+'-elbow'];wr=joints[side+'-hand']
   sleeve_l=1 if robe else (.60 if mode=='guard' else .30)
   # short, medium and long sleeve cut intentionally differentiated per role.
   if mode in ['wind','scribe','delegate','keeper','overlap','royal','travel','cloak','hollow']:sleeve_l=.88
   if mode in ['festival','teacher']:sleeve_l=.38
   path=spline([sh+np.array([sgn*-.017,0,.018]),sh,sh*.52+el*.48,el,el*(.42)+wr*.58],55)
   path=path[:round(55*sleeve_l)]
   # determine offset direction and local radii envelope. Separate from torso because arm moves, but seam is proper layered coverage.
   tan=unit(np.gradient(path,axis=0));bx=unit(np.cross(tan,[0,1,0]));ny=unit(np.cross(bx,tan));rad=[]
   for pp,k in zip(path,tan):
    d=pts-pp;along=d@k;mask=(abs(along)<.024)&(np.linalg.norm(d,axis=1)<.115)
    q=d[mask]
    if len(q):
     r=np.linalg.norm(q-(q@k)[:,None]*k,axis=1)
     val=np.percentile(r,85)+.012
    else:val=.056
    rad.append(np.clip(val,.042,.105))
   rad=gaussian_filter1d(np.array(rad),2.5)
   if mode in ['hollow','wind','royal']:rad+=.017*sin(pi*lin(len(rad)))+.012*lin(len(rad))
   a=wheel(72)[None,:,None];u=lin(len(path))[:,None]
   # sleeve radii and fold around wrist; no collision intentionally tested by subsequent QA.
   ss=path[:,None]+(rad[:,None,None]+.0024*cos(a*7+u[:,:,None]*2))* (bx[:,None]*sin(a)+ny[:,None]*cos(a))
   sleevec=color_lerp(primary,secondary,sm(.92,.985,u)+0*a[:,:,0]);sleevec=color_lerp(sleevec,accent,(ga(u,.91,.022)*.5+0*a[:,:,0]))
   A.grid('Fitted sleeve '+side,ss,sleevec,0,True,False,side+'-upperarm')
 # garment-specific overlayer and accessories
 if mode in ['royal','delegate','cloak','wind','hollow','teacher']:
  # back cape or long angavastram from shoulder to near calf, broad natural fold thickness.
  side=-1 if mode in ['wind','teacher']else 1
  z0=top-.065;z1=hem+.16 if mode in ['cloak','hollow','royal'] else waist-.20
  uu=lin(82)[:,None];vv=lin(45)[None,:];z=z0+(z1-z0)*uu
  centerangle=side*(1.9+(.45 if mode=='teacher'else .7)*uu)
  span=(.72 if mode in ['cloak','royal','hollow']else .40)*(1+.30*uu)
  a=centerangle+span*(vv-.5)
  # around posterior body shell, no floating balloon.
  rz=up(np.clip(z,zup[0],zup[-1]));lidx=np.clip(np.searchsorted(zlo,z)-1,0,len(zlo)-1)
  rx=np.where(z<zup[0],rlo[lidx,0],rz[:,:,0]);ry=np.where(z<zup[0],rlo[lidx,1],rz[:,:,1]);yy=np.where(z<zup[0],ylo[lidx],uy(z))
  fold=.010+.011*sin(vv*pi*5)*sin(pi*uu)**.6+.010*uu
  Q=v((rx+.022+fold)*sin(a),yy-(ry+.022+fold)*cos(a),z+0*a+.018*(vv-.5)*sin(pi*uu))
  cl=color_lerp(secondary,primary,.14+.27*cos(vv*pi*5)+0*uu)
  border=(1-sm(.01,.07,vv)*sm(.99,.93,vv))+0*uu
  cl=color_lerp(cl,accent,np.maximum(border,sm(.92,1,uu))*.78)
  A.grid('Shoulder attached flowing cloth panel',Q,cl,0,False,False,'torso')
 if False and mode=='guard':
  # woven quilted placket and waist key attachment, nonmetallic as canon.
  for row in range(5):
   zz=waist+.06+row*.04
   t=lin(40);aa=-.85+1.7*t
   A.tube('Quilt stitch horizontal '+str(row),torso_surface(zz+0*t,aa,.0035),.00105,accent,0,n=5,normal=(0,0,1),bind='torso')
 if mode=='hollow':
  # closed hollow chest motif, not a physical hole exposing body.
  t=wheel(96);z0=waist+.25;zz=z0+.075*cos(t);aa=.25*sin(t)
  Q=torso_surface(zz,aa,.004)
  A.tube('Closed dark chest emblem edging',Q,.003,'50343e',0,n=8,normal=(0,-1,0),loop=True,bind='torso')
  uu=lin(24)[:,None];t=wheel(100)[None,:]
  A.grid('Closed ash-black chest emblem',torso_surface(z0+.073*uu*cos(t),.243*uu*sin(t),.003+.0007*uu),'201e26',0,True,False,'torso')
def headgear(A,Hd,D,P):
 mode=D['hair'];col1,col2,col3=P['design']['colors'];q=Hd
 if mode in ['wrap','turban','band','wind','hood','royal','bald']:
  a=wheel(144)[None,:];u=lin(30)[:,None]
  if mode=='hood':
   # Hood as open mask around lower side temples, not covering eyes.
   aa=np.linspace(.69,2*pi-.69,122)[None,:]; end=58+44*cos(aa)
   yy=end+(222.5-end)*lin(60)[:,None]
   p,n=q.scalp(aa,yy,11+5*sin(pi*lin(60))[:,None]);c=color_lerp(col1,col2,.15+.24*sin(aa*4)+.13*sm(100,220,yy))
   A.grid('Travel hood · open face contour',p,c,0,False)
   for aa in [.69,2*pi-.69]:
    yy=np.linspace(94,221,65);pp,_=q.scalp(aa+0*yy,yy,12)
    A.tube('Hood rolled hem',pp,.0022,col2,0,n=9)
  elif mode in ['royal','bald']:
   # Closed continuous iron / royal crown ring plus distinct pointed upper silhouette.
   yy=152+(41 if mode=='royal' else 55)*u
   p,n=q.scalp(a,yy,8.5+4.5*u)
   # crown sides not a cylinder floating: lower band conforms scalp and upper tooth profile.
   zoff=(.015 if mode=='royal' else .028)*sm(.66,1,u)*np.maximum(0,cos(a*(9 if mode=='royal' else 7)))**1.7
   p[:,:,2]+=zoff
   base='cda64f' if mode=='royal' else '292a32';edge='f0ca75' if mode=='royal' else '665460'
   paint=color_lerp(base,edge,ga(u,.055,.044)+ga(u,.89,.044)+.17*(cos(a*12)+1)/2)
   A.grid('Crown · formed open ring',p,paint,2)
   if mode=='royal':
    for j in range(9):
     aa=wheel(9)[j];pt,n=q.scalp(np.array([aa]),np.array([177]),12)
     A.ellipsoid('Inset royal gem '+str(j),pt[0]+n[0]*.0015,[.0065,.0045,.0068],'a93432' if j%2==0 else '4c6e72',2,n=18,m=12)
  else:
   low={'wrap':131,'turban':143,'band':135,'wind':142}[mode];hi={'wrap':204,'turban':225,'band':151,'wind':174}[mode]
   yy=low+(hi-low)*u+.9*sin(a*5)*sin(pi*u)
   p,n=q.scalp(a,yy,{'wrap':5,'turban':12,'band':3.2,'wind':4}[mode]+3.2*sin(u*pi*7))
   c=color_lerp(col1,col2,.28+.20*cos(u*2*pi*7)+0*a)
   c=color_lerp(c,col3,ga(u,.08,.05)+ga(u,.94,.05)+0*a)
   A.grid('Wrapped head cloth with folds',p,c,0)
   if mode=='wind':
    for side in [-1,1]:
     u=lin(50)[:,None];v0=lin(16)[None,:];start,_=q.scalp(np.array([2.8*side]),np.array([155]),5.5)
     center=start[0]+v(side*(.018+.055*u[:,0]),.014+.033*u[:,0],-.29*u[:,0])
     pp=center[:,None]+v((v0-.5)*.047*(1-.35*u)+0*u,.012*sin(5*u+v0*pi),.003*sin(v0*2*pi)+0*u)
     A.grid('Wind headcloth trailing ribbon '+str(side),pp,color_lerp(col1,col2,.3+.14*sin(v0*pi)+0*u),0,False)
def make(role):
 P=PROFILES[role];D=DIRECT[role];A=Asset()
 p,g,ids,joints,H,rest=raw_body(P,D);A.joints=joints
 he=Head(A,P,D,H,joints['neck'])
 cropped_body(A,p,g,P,D,he,joints,H)
 he.build()
 garment(A,P,D,H,p[ids],joints,he,p,g,rest)
 headgear(A,he,D,P)
 return A,H,he
def main():
 role=sys.argv[1] if len(sys.argv)>1 else 'dronavarma'
 out=ROOT/'out'/role;out.mkdir(parents=True,exist_ok=True)
 A,H,he=make(role);M=A.raster();A.save(out/'geometry.npz')
 # existing user-approved C++ raster; physical face near and four views.
 os.chdir(BASE/'raster')
 for name,a in [('front',0),('threequarter',35),('side',90),('back',180)]:
  view(M,a=a,z=H*.50,h=H*1.12,w=450,H=730,s=2,dist=H*2.8,target=(0,-.007,H*.511)).save(out/(name+'.jpg'),quality=94,subsampling=0)
 for name,a in [('face',0),('face34',36)]:
  view(M,a=a,z=H-he.faceLen*.48,h=he.faceLen*1.48,w=520,H=570,s=2,dist=1.22,target=(0,he.y0-.025,H-he.faceLen*.48)).save(out/(name+'.jpg'),quality=96,subsampling=0)
 qa=dict(role=role,design=DIRECT[role],bible=BIBLE.get(role,{}),source=PROFILES[role],mesh_count=len(A.sections),verts=sum(len(s[1]) for s in A.sections),quad_faces=sum(len(s[2]) for s in A.sections if s[2].shape[1]==4),tri_faces=sum(len(s[2]) for s in A.sections if s[2].shape[1]==3),body_source_sha=hashlib.sha256((DATA/'base.obj').read_bytes()).hexdigest(),exact_model_approved=False)
 (out/'metadata.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False))
 print(role,qa['mesh_count'],qa['verts'],qa['quad_faces'],qa['tri_faces'],flush=True)
if __name__=='__main__':main()
