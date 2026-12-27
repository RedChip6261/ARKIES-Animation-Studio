from chinni import *
from PIL import ImageDraw, ImageFont
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parents[1]
class NativeMonkeyFace(MonkeyFace):
 def __init__(self,d,z0,cy,p,fs):
  super().__init__(d,z0,cy);self.h=.151;self.w=.071;self.dep=.067
  pp=p[(p[:,2]>.231)&(p[:,1]<-.006)]
  self.tree=cKDTree(pp[:,[0,2]]);self.points=pp
  self.head=p[(p[:,2]>.219)&(abs(p[:,0])<.08)];x=self.head[:,0];y=self.head[:,1]-self.cy
  aa=np.arctan2(x,-y);rr=np.hypot(x,y);zz=self.head[:,2]
  coords=np.column_stack([aa*.066,zz]);self.surf_tree=cKDTree(np.vstack([coords,coords+[2*pi*.066,0],coords+[-2*pi*.066,0]]));self.rad=np.tile(rr,3)
  tris=np.array([[f[0],f[k],f[k+1]] for f in fs for k in range(1,len(f)-1)])
  tri=p[tris];self.tri=tri[tri[:,:,2].max(1)>.224]
  self.tritree=cKDTree(self.tri[:,:,[0,2]].mean(1))
 def surface(self,a,y,extra=0):
  a,y,extra=np.broadcast_arrays(a,y,extra);zz=self.z0+y*self.h
  query=np.column_stack([(np.arctan2(np.sin(a),np.cos(a))*.066).ravel(),zz.ravel()]);dist,idx=self.surf_tree.query(query,k=7);wt=1/(.0006+dist)**3
  rad=(self.rad[idx]*wt).sum(1)/wt.sum(1);rad=rad.reshape(a.shape)+extra
  return v(rad*np.sin(a),self.cy-rad*np.cos(a),zz)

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
  t=lin(38);h=sin(pi*t);x=(t*2-1)*.018;mid=.345;self.patch(M,x,mid+.013*h,mid-.015*h,'993a27',lambda b:.0022+.0022*sin(pi*b)*h,9)
  for side in [-1,1]:self.rail(M,side*(.004+.013*t),.327-.015*h,.0011*h,'4d2f25',.0035,3)
  t=lin(56);x=(t*2-1)*.027;h=sin(pi*t)
  self.rail(M,x,.197+.029*((2*t-1)**2),.0013*h,'673124',.0027,3)
  self.rail(M,x*.47,.203+.01*h,.0007*h,'e8a46a',.002,1)
  for side in [-1,1]:
   M.section('Chinni • sculpted rounded ear '+str(side))
   center=np.array([side*.076,self.cy+.001,self.z0+.076])
   M.ball(center,[.027,.020,.031],'c6642b',1,n=48,m=26)
   M.ball(center+np.array([side*.004,-.016,0]),[.017,.009,.023],'ebae72',1,n=36,m=22)
   a=wheel(45);q=center+v(side*(.006+.016*cos(a)),-.020+0*a,.026*sin(a))
   M.tube(q,.0020,'d37a3e',1,8,normal=(0,1,0),loop=True)
 def point(self,x,y,extra=0):
  x,y,extra=np.broadcast_arrays(x,y,extra);z=self.z0+y*self.h
  query=np.column_stack([x.ravel(),z.ravel()])
  dst,idx=self.tree.query(query,k=4);val=self.points[idx,1]
  weights=1/(.0008+dst)**2
  yy=(val*weights).sum(1)/weights.sum(1)
  # Exact projected triangle ray hit removes the eye/eyelid depth fighting
  # caused by the previous weighted-nearest-vertex approximation.
  dd,ix=self.tritree.query(query,k=36);tr=self.tri[ix];a=tr[:,:,0][:,:,[0,2]];b=tr[:,:,1][:,:,[0,2]];c=tr[:,:,2][:,:,[0,2]];v0=b-a;v1=c-a;v2=query[:,None,:]-a
  den=v0[:,:,0]*v1[:,:,1]-v0[:,:,1]*v1[:,:,0];den=np.where(abs(den)>1e-12,den,1e-12)
  u=(v2[:,:,0]*v1[:,:,1]-v2[:,:,1]*v1[:,:,0])/den;w=(v0[:,:,0]*v2[:,:,1]-v0[:,:,1]*v2[:,:,0])/den
  vals=tr[:,:,0,1]+u*(tr[:,:,1,1]-tr[:,:,0,1])+w*(tr[:,:,2,1]-tr[:,:,0,1]);valid=(u>=-1e-5)&(w>=-1e-5)&(u+w<=1.00001)
  hit=np.min(np.where(valid,vals,np.inf),axis=1);yy=np.where(np.isfinite(hit),hit,yy)
  yy=yy.reshape(x.shape)-extra-.00125
  return v(x,yy,z)
def build():
 d=dict(label='Chinni · spirit-monkey cub',height=.39,heads=2.6,age='tiny cub (canon)',sex='male',stage='child',eth=.8,muscle=0,weight=0,build=.82,hips=.87,skin='c76b32',hair='d67b32',hair_style='spirit',face=dict(width=.138,depth=.126,jaw=1,chin=1,cheek=1,nose=1,nosew=1,eye=1.3,eyeslope=0,brow=.1,mouth=1,lip=1),costume='fur',palette=['b75d29','e5a35e','f4cf83','6e331e'],note='Tiny spirit-monkey cub; ember-orange fur, curled tail. Independent connected simian anatomy from sculpted and retopologized body.')
 M=NativeMesh();p=np.load(ROOT/'work/chinni_body_quad_repaired.npz')['p'];fs=json.load(open(ROOT/'work/chinni_body_faces.json'));p=np.asarray(p,float);p[:,2]-=p[:,2].min()
 off=float(np.load(ROOT/'work/chinni_body_quad_repaired.npz')['p'][:,2].min())
 # Slightly stronger macaque muzzle; native vertex deformation, not floating face.
 z=p[:,2]+off;mask=ga(z,.258,.027)*ga(p[:,0],0,.040)*sm(-.008,-.054,p[:,1]);p[:,1]-=.010*mask
 # soften shoulder-neck transition and gentle taper of lower forearm
 m=ga(z,.197,.023)*sm(.037,.08,abs(p[:,0]));p[:,0]*=1-.055*m
 z0=.222-off;face=NativeMonkeyFace(d,z0,-.003,p,fs)
 n=normals(p,fs);cs=np.broadcast_to(rgb('c46a29'),p.shape).copy()
 front=sm(.025,-.03,p[:,1])
 chest=ga(p[:,0],0,.050)*ga(p[:,2],.145,.069)*front
 cs=grad(cs,'efb16a',chest*.97)
 yn=(p[:,2]-z0)/.151
 mask=sm(.04,.22,yn)*sm(.80,.62,yn)*sm(.071,.046,abs(p[:,0]))*sm(-.001,-.045,p[:,1])
 cs=grad(cs,'f5c48b',mask*.95)
 # paw ends warmer with lighter muzzle and amber fur, not nude human anatomy
 warm=ga(p[:,2],.018,.035)*front
 cs=grad(cs,'b75522',warm*.30)
 cs=grad(cs,'a94d24',.08+(.08*(.5+.5*np.cos(p[:,2]*125+p[:,0]*45)))*(1-mask))
 M.section('Chinni • continuous organic remeshed and retopologized simian skin');M.addpoly(p,fs,cs,1)
 face.features(M)
 # Actual swept clumps along cranium cheeks and top. Keep orange fur, do not mimic human hair style.
 for side in [-1,1]:
  for k in range(3):
   t=lin(40)[:,None];w=lin(14)[None,:]*2-1
   a=side*(.03+.12*k)+side*(.72+.18*k)*t+.20*w*sin(pi*t)**.6
   yy=.858+.068*sin(pi*t)-(.16+.035*k)*t+0*w
   rad=.0007+.004*(1-w*w).clip(0,1)*sin(pi*t)**.5
   q=face.surface(a,yy,rad);M.section('Chinni • swept ember fur tufts');M.patch(q,grad('a84618','ed8c37',.30+.31*ga(w,-.3,.4)*sin(pi*t)),4,False)
 # little cheek whisker fur locks and crown tuft, actual small raised organic wedges.
 for side in [-1,1]:
  for k in range(3):
   t=lin(32)[:,None];w=lin(12)[None,:]*2-1
   a=side*(1.11+.06*k+.25*t+.08*w*sin(pi*t));yy=.48-.15*t+.05*k+0*w
   q=face.surface(a,yy,.001+.006*sin(pi*t)*np.sqrt(np.clip(1-w*w,0,1)))
   M.section('Chinni • cheek fur tufts');M.patch(q,grad('af4b22','db7c31',.48+.23*ga(w,-.1,.3)*sin(pi*t)),4,False)
 M.join();o,r=write_asset('chinni',M,d,{}, {},dict(scope='fused organic sculpt, native quad remesh, connected tail'),face)
 # keep actual camera framing wide to show tail and feet.
 render_sheets('chinni',M,d,face,o)
 # Square camera panels with bounds-aware 18% margin; tail and paws remain visible.
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
 W=600;sheet=Image.new('RGB',(4*W,695),'#1b2630');draw=ImageDraw.Draw(sheet)
 draw.text((24,20),'CHINNI • EMBER SPIRIT-MONKEY | NATIVE V5',font=font,fill='#ffdbb1')
 draw.text((24,57),'Actual native sculpt with pan-visible tail, paws, round ears and muzzle • review only',font=small,fill='#cfdbda')
 lo,hi=M.p.min(0),M.p.max(0);center=(lo+hi)/2;size=max(hi-lo)*1.25
 for i,(angle,label)in enumerate(zip([0,45,90,180],['FRONT','THREE-QUARTER','PROFILE','BACK'])):
  img=view(M,angle,target=center,h=size,w=W,H=W,s=1,dist=size*2.8);sheet.paste(img,(i*W,88));draw.text((i*W+14,670),label,font=small,fill='#ffffff')
 sheet.save(o/'four_view.jpg',quality=95,subsampling=0);print(r['counts'],flush=True)
if __name__=='__main__':build()
