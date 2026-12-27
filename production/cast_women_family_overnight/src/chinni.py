"""Original canonical ember-orange spirit-monkey cub, not generic human recolour.
Artistic static proof. Body cage adapted from lawful neutral joint topology,
with new simian cranial meridians, muzzle, rounded ears, paw silhouette, tail.
"""
from wardrobe import *
class MonkeyFace(Face):
 def __init__(self,d,z0,cy):
  super().__init__(d,z0,cy);self.w=.067;self.dep=.063;self.h=.157
  r=np.array([[0,.36,.61,.25],[.06,.54,.76,.38],[.14,.74,.87,.61],[.25,.94,.96,.80],[.43,1.02,.98,.99],[.57,1.05,.92,1.04],[.76,.94,.86,.99],[.88,.75,.69,.84],[.96,.44,.36,.48],[1,.006,.004,.009]])
  self.section=PchipInterpolator(r[:,0],r[:,1:],axis=0)
 def front(self,x,y):
  r,f,b=np.moveaxis(self.widths(y),-1,0);a=abs(x)
  out=f*np.clip(1-(x/r.clip(.0001))**2,0,1)**.58
  out+=.013*ga(a,0,.027)*ga(y,.26,.14) # projecting short macaque muzzle
  out+=.0045*ga(a,.019,.019)*ga(y,.24,.085)
  out-=.0075*ga(a,.027,.013)*ga(y,.48,.105)
  out+=.007*ga(a,0,.015)*ga(y,.42,.08)
  return out
 def features(self,M):
  for side in [-1,1]:
   M.section('Chinni • huge glossy eye '+str(side))
   t=lin(84);h=sin(pi*t).clip(0,1);x=side*(.0095+.035*t)
   mid=.49-.014*(t-.5);up=mid+.093*h**.72;lo=mid-.068*h**.8
   b=lin(43)[:,None];yy=lo*(1-b)+up*b
   q=self.point(x,yy,.0008+.0032*sin(pi*b)*h+.0016*h)
   rr=np.hypot(abs(x)-.027,(yy-.49)*self.h)
   white=grad('d7a47d','fff0c7',sm(.92,.35,b)+0*x)
   iris=grad('552e22','d49a37',sm(.008,-.005,(yy-.49)*self.h))
   iris=grad(iris,'241b1c',sm(.010,.0079,rr));c=grad(white,iris,sm(.013,.012,rr))
   c=grad(c,'fff7dc',sm(.003,.0019,np.hypot(abs(x)-.024,(yy-.52)*self.h)))
   M.patch(q,c,3,False,side<0)
   self.patch(M,x,up+.015*h,up-.005*h,'8f4624',.0031,7,1)
   self.rail(M,x,lo,.00085*h,'7a3a20',.0015)
   self.rail(M,x,up,.0015*h,'402927',.0030,3)
   bx=side*(.012+.036*t);by=.605+.042*h
   self.patch(M,bx,by+.019*h,by-.009*h,'8e4120',.002,8)
  M.section('Chinni • rounded macaque nose and smile')
  t=lin(38);h=sin(pi*t);x=(t*2-1)*.014;mid=.365;self.patch(M,x,mid+.013*h,mid-.015*h,'993a27',lambda b:.0022+.0022*sin(pi*b)*h,9)
  for side in [-1,1]:self.rail(M,side*(.003+.010*t),.347-.015*h,.0011*h,'4d2f25',.0035,3)
  t=lin(56);x=(t*2-1)*.023;h=sin(pi*t)
  self.rail(M,x,.219+.032*((2*t-1)**2),.0013*h,'673124',.0027,3)
  self.rail(M,x*.47,.203+.01*h,.0007*h,'e8a46a',.002,1)
  for side in [-1,1]:
   M.section('Chinni • sculpted rounded ear '+str(side))
   center=np.array([side*.063,self.cy+.007,self.z0+.076])
   M.ball(center,[.021,.017,.030],'c6642b',1,n=48,m=26)
   M.ball(center+np.array([side*.005,-.011,0]),[.014,.009,.022],'ebae72',1,n=36,m=22)
   a=wheel(45);q=center+v(side*(.009+.011*cos(a)),-.016+0*a,.024*sin(a))
   M.tube(q,.0020,'d37a3e',1,8,normal=(0,1,0),loop=True)
def build():
 d=dict(label='Chinni · spirit-monkey cub',height=.50,heads=3.15,age='small cub (canon)',sex='male',stage='child',eth=.8,muscle=0,weight=0,build=.82,hips=.87,skin='c76b32',hair='d67b32',hair_style='spirit',face=dict(width=.138,depth=.126,jaw=1,chin=1,cheek=1,nose=1,nosew=1,eye=1.3,eyeslope=0,brow=.1,mouth=1,lip=1),costume='fur',palette=['b75d29','e5a35e','f4cf83','6e331e'],note='Tiny spirit-monkey cub; ember-orange fur, curled tail, senses hidden power and steals peanuts. Height only casting proposal.')
 M=NativeMesh();P,F,j,morphs=read_body(d)
 # shorter simian legs, compact shoulders; actual digits elongated in forearms.
 # Skin entirely covered by sculpted orange fur colour; no human nude anatomy intended.
 H=d['height'];P[:,2]*=.82
 for x in j:j[x][2]*=.82
 fac=sm(.20,.02,P[:,2]);P[:,0]*=1+.17*fac
 for side in [-1,1]:
  mask=sm(.045,.14,side*P[:,0])*sm(.18,.25,P[:,2])
  P[:,0]+=side*.016*mask;P[:,2]-=.025*mask
 cut=j['joint-neck'][2]+.003;p,f,bids,a,ctr=clip_body(P,F,cut)
 z0=cut+.015;face=MonkeyFace(d,z0,ctr[1]);integ,fs=face.fullhead(M,p,f,bids,a,ctr)
 # Recolor exact connected mesh with orange fur and heart-shaped face mask.
 co=integ;norm=(co[:,2]-face.z0)/face.h
 cs=np.broadcast_to(rgb('cc6c29'),co.shape).copy()
 front=sm(.015,-.04,co[:,1])
 chest=ga(co[:,0],0,.060)*ga(co[:,2],z0-.09,.08)*front
 cs=grad(cs,'f0b678',chest*.83)
 mask=sm(.10,.22,norm)*sm(.87,.62,norm)*sm(.069,.040,abs(co[:,0]))*sm(face.cy+.01,face.cy-.035,co[:,1])
 cs=grad(cs,'f1b87b',mask*.96)
 # color variations indicate fur without obscuring body volume.
 cs=grad(cs,'a2431d',.13*(.5+.5*np.sin(co[:,2]*140+co[:,0]*46))*(1-mask))
 M.cs[0]=cs.astype('f');face.features(M)
 M.section('Chinni • tapered crown fur crown and cheek locks')
 for side in [-1,1]:
  for k in range(5):
   t=lin(43)[:,None];w=lin(12)[None,:]*2-1
   aa=side*(.09+.15*k)+side*(.65+.10*k)*t+.23*w*sin(pi*t)**.62
   yy=.94+.067*sin(pi*t)-(.12+.025*k)*t+0*w
   q=face.surface(aa,yy,.004+.009*sin(pi*t)*np.sqrt(np.clip(1-w*w,0,1)))
   M.patch(q,grad('b65a25','ef9238',.12+.38*ga(w,-.25,.43)*sin(pi*t)),4,False)
 # Curl tail starts on sacrum and extends behind as native quad rings.
 root=j['joint-pelvis']+np.array([0,.036,-.028]);t=lin(87)
 path=root+v(.03*sin(pi*t), .02+.15*sm(0,.54,t)+.067*sin(2*pi*(t-.40))*sm(.40,.60,t),.02+.12*sm(.20,.65,t)+.064*cos(2*pi*(t-.38))*sm(.45,.70,t))
 path[:5]=mix(root,path[:5],lin(5)[:,None]);rr=.013*(1-.62*t)+.002
 M.section('Chinni • curled continuous prehensile tail');M.tube(path,rr,grad('bf5d24','e58836',.2+.35*sm(.5,1,t)),4,18,normal=(1,0,0))
 # Tail tip cap integrated into last silhouette.
 M.ball(path[-1],[rr[-1]]*3,'e28636',4,n=24,m=15)
 M.join();o,rec=write_asset('chinni',M,d,j,morphs,dict(tail='actual curled quad tube'),face);render_sheets('chinni',M,d,face,o);print(rec['counts'],flush=True)
if __name__=='__main__':build()
