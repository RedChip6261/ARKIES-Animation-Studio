"""Original per-role organic quad construction, independently authored meridians.
CC0 MakeHuman body cages are morph-selected per design; no Krishna body/face copied.
Native source quad data is retained for Blender, actual C++ raster used for review.
"""
from form import *
from designs import D
from collections import defaultdict,Counter
import hashlib,struct
from scipy.spatial import cKDTree
ROOT=Path(__file__).parent.parent
OUT=ROOT/'output';OUT.mkdir(exist_ok=True)
class NativeMesh(Mesh):
 def __init__(self):super().__init__(); self.poly=[]
 def addpoly(self,p,faces,col,kind=1,weight=None):
  offs=self.n;ts=[]
  for f in faces:
   self.poly.append([int(v)+offs for v in f])
   ts.extend([[f[0],f[j],f[j+1]] for j in range(1,len(f)-1)])
  super().add(np.asarray(p),np.asarray(ts,np.int32),col,kind,weight)
 def add(self,q,t,col,kind=0,weight=None):
  offs=self.n;self.poly.extend((np.asarray(t,np.int64)+offs).tolist())
  super().add(q,t,col,kind,weight)
 def patch(self,q,col,kind=0,wrap=True,back=False,full=False):
  q=np.asarray(q);m,n=q.shape[:2];faces=[]
  for i in range(m if full else m-1):
   for j in range(n if wrap else n-1):
    f=[i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j]
    faces.append(f[::-1]if back else f)
  self.addpoly(q.reshape(-1,3),faces,np.broadcast_to(np.asarray(col) if not isinstance(col,str) else rgb(col),q.shape).reshape(-1,3),kind)
def read_body(d):
 V=[];groups=defaultdict(list);g=''
 for l in (ROOT/'data/base.obj').read_text().splitlines():
  a=l.split()
  if not a:continue
  if a[0]=='v':V.append([float(x)for x in a[1:4]])
  if a[0]=='g':g=a[1]
  if a[0]=='f':groups[g].append([int(x.split('/')[0])-1 for x in a[1:]])
 V=np.array(V,float)
 st=d['stage'];sex=d['sex'];eth=d['eth']
 young=1 if st in ['young','adult'] else .62 if st=='mature' else .82 if st=='teen' else 0
 child=1 if st=='child' else .18 if st=='teen' else 0
 old=1 if st=='elder' else .38 if st=='mature' else 0
 targets={}
 for type,wt in [('young',young),('child',child),('old',old)]:
  if wt:
   for race,b in [('asian',eth),('caucasian',1-eth)]:targets[f'{race}-{sex}-{type}']=wt*b
 if sex=='male' and st not in ['child']:
  if abs(d['muscle'])>.02:targets[f'universal-male-young-{"max" if d["muscle"]>0 else "min"}muscle-averageweight']=abs(d['muscle'])
  if d['weight']>.04:targets['universal-male-young-averagemuscle-maxweight']=d['weight']
 for fn,w in targets.items():
  q=ROOT/'data'/(fn+'.target')
  if not q.exists():raise RuntimeError('missing approved morph '+fn)
  for l in q.read_text().splitlines():
   a=l.split()
   if len(a)==4 and a[0].isdigit():V[int(a[0])]+=w*np.array([float(x)for x in a[1:]])
 ids=sorted(set(i for f in groups['body']for i in f));p=V[ids];lo,hi=p[:,1].min(),p[:,1].max()
 k=d['height']/(hi-lo);P=np.column_stack([V[:,0]*k,-V[:,2]*k,(V[:,1]-lo)*k])
 # independent shoulder/hip width and limb shape; continuous skin, helper joints
 z=P[:,2]/d['height'];x=P[:,0]
 weight=.1+ga(z,.73,.18)*.9
 P[:,0]*=1+(d['build']-1)*weight+(d['hips']-1)*ga(z,.51,.11)
 joints={}
 for name in groups:
  if name.startswith('joint-') or name.startswith('helper-'):
   ids2=list(set(i for f in groups[name]for i in f))
   if ids2:joints[name]=P[ids2].mean(0)
 # Rest pose from actual shoulder and elbow joint locations, transform fingers and
 # skin together. Blend over shoulder/elbow instead of disconnected caps.
 initial=P.copy()
 for side,s in [('l',1),('r',-1)]:
  sh=joints[f'joint-{side}-shoulder'];el=joints[f'joint-{side}-elbow'];wr=joints[f'joint-{side}-hand']
  # Handle MakeHuman sign explicitly.
  assert sh[0]*s>0,(side,sh)
  a=rot_y=np.deg2rad(s*(17 if st!='child' else 15))
  R=np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
  sig=sm(abs(sh[0])*.82,abs(sh[0])*1.40,s*initial[:,0]) * sm(sh[2]+.13,sh[2]+.045,initial[:,2]) * sm(.45*d['height'],.52*d['height'],initial[:,2])
  # shoulder region is wide; maintain torso skin when arm moves.
  mask=sig[:,None];p=(initial-sh)@R.T+sh;P+=mask*(p-initial)
  el1=(el-sh)@R.T+sh
  ax=(el-sh)/np.linalg.norm(el-sh); ff=sm(np.linalg.norm(el-sh)*.83,np.linalg.norm(el-sh)*1.16,(initial-sh)@ax)
  ff*=sig
  b=np.deg2rad(13 if st!='child' else 11)
  R2=np.array([[1,0,0],[0,cos(b),-sin(b)],[0,sin(b),cos(b)]])
  P+=(ff[:,None])*((P-el1)@R2.T+el1-P)
  for name in list(joints):
   p0=joints[name]
   if name.startswith('joint-'+side+'-') and any(x in name for x in ['shoulder','elbow','hand','finger']):
    if 'shoulder' in name:continue
    p1=(p0-sh)@R.T+sh
    if not 'elbow' in name:p1=(p1-el1)@R2.T+el1
    joints[name]=p1
 # narrow lower legs into stable standing stance, not arms
 low=sm(.49*d['height'],.24*d['height'],P[:,2])*sm(.24*d['height'],.17*d['height'],abs(P[:,0])); P[:,0]*=1-.30*low
 for name in joints:
  if any(k in name for k in ['hip','knee','ankle','foot','toe']):joints[name][0]*=1-.30*sm(.49*d['height'],.24*d['height'],joints[name][2])
 # normalize foot contact
 zmin=P[ids,2].min();P[:,2]-=zmin
 for name in joints:joints[name][2]-=zmin
 F=groups['body'];return P,F,joints,targets
def clip_body(P,F,zcut):
 # Clip original connected anatomical cage at a plane through upper neck, so
 # independent face/head can be bridged onto exact body boundary.
 points=[];faces=[];index={}
 def idx(p):
  k=tuple(np.round(p,8))
  if k not in index:index[k]=len(points);points.append(np.array(p))
  return index[k]
 for f in F:
  ps=P[np.asarray(f)];res=[]
  for i,a in enumerate(ps):
   b=ps[(i+1)%len(ps)];inside=a[2]<=zcut;ib=b[2]<=zcut
   if inside:res.append(a)
   if inside!=ib:
    q=a+(b-a)*((zcut-a[2])/(b[2]-a[2]));q[2]=zcut;res.append(q)
  if len(res)>2:
   fi=list(dict.fromkeys(idx(q)for q in res))
   if len(fi)>2:faces.append(fi)
 points=np.asarray(points);bids=np.where(abs(points[:,2]-zcut)<1.e-7)[0]
 # ring ordered from actual intersection points, projected angle around neck axis
 if len(bids)<12:raise RuntimeError(f'invalid neck cut with {len(bids)} points')
 ctr=points[bids].mean(0);a=np.mod(np.arctan2(points[bids,0]-ctr[0],-(points[bids,1]-ctr[1])),2*pi)
 order=np.argsort(a);bids=bids[order];a=a[order]
 return points,faces,bids,a,ctr
def tri_faces(faces):
 return np.asarray([[f[0],f[i],f[i+1]]for f in faces for i in range(1,len(f)-1)],np.int32)
def normals(p,faces):
 t=tri_faces(faces);a=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);n=np.zeros_like(p);np.add.at(n,t[:,0],a);np.add.at(n,t[:,1],a);np.add.at(n,t[:,2],a)
 return unit(n)
def face_color(d,p,yn=None,x=None):
 base=rgb(d['skin'])
 if yn is None:
  z=p[:,2]/d['height'];x=p[:,0];shade=.10*ga(z,.53,.09)+.06*ga(z,.85,.13);return base[None,:]*(1-shade[:,None])
 red=rgb('a35343');highlight=rgb('edab78')
 c=np.broadcast_to(base,(*np.shape(yn),3)).copy()
 blush=.19*ga(abs(x),.047,.024)*ga(yn,.40,.12)
 c=mix(c,red,blush[...,None])
 tint=.12*ga(abs(x),.015,.023)*ga(yn,.53,.20)
 return mix(c,highlight,tint[...,None])
class Face:
 def __init__(self,d,z0,cy):
  self.d=d;self.p=d['face'];self.z0=z0;self.cy=cy-.015
  self.h=d['height']/d['heads'];self.w=self.p['width']/2*(d['height']/1.70)**.18;self.dep=self.p['depth']/2*(d['height']/1.70)**.15
  if d['stage']=='child':self.w*=.80;self.dep*=.80
  # Individual jaw, cheek and chin controls, with front and rear skull depths.
  rows=np.array([[0,.38,.68,.22],[.028,.49,.81,.36],[.07,.65,.92,.47],[.13,.79,.95,.62],[.22,.91,.91,.74],[.33,.97,.92,.86],[.43,.99,.95,.93],[.53,1,.91,.98],[.64,.98,.93,1.02],[.75,.95,.90,1.04],[.85,.82,.78,.97],[.93,.60,.60,.77],[.98,.31,.29,.44],[1.0,.006,.009,.012]])
  rows[:,1]*=1+(self.p['jaw']-1)*np.exp(-((rows[:,0]-.17)/.21)**2)+(self.p['cheek']-1)*np.exp(-((rows[:,0]-.42)/.17)**2)
  rows[:,1]*=1+(self.p['chin']-.78)*np.exp(-((rows[:,0]-.04)/.10)**2)*.7
  self.section=PchipInterpolator(rows[:,0],rows[:,1:],axis=0)
 def widths(self,y):return self.section(np.clip(y,0,1))*np.array([self.w,self.dep,self.dep])
 def front(self,x,y):
  y=np.asarray(y);x=np.asarray(x);r,f,b=np.moveaxis(self.widths(y),-1,0);a=abs(x)
  dome=f*np.clip(1-(x/r.clip(.0001))**2,0,1)**(.44+.08*sm(.65,.94,y))
  # cheekbones, chin, lips philtrum, brow, actual nasal projection in metres
  dome+=.006*self.p['cheek']*ga(a,.044,.023)*ga(y,.40,.105)
  dome+=.003*self.p['chin']*ga(a,0,.031)*ga(y,.12,.08)
  dome-=.004*ga(a,.038,.020)*ga(y,.49,.07)
  dome+=.003*ga(a,.040,.024)*ga(y,.57,.08)
  dome+=self.p['nose']*(.013*ga(a,0,.010*self.p['nosew'])*ga(y,.435,.115)+.020*ga(a,0,.012*self.p['nosew'])*ga(y,.337,.052)+.006*ga(a,.012*self.p['nosew'],.006)*ga(y,.316,.035))
  dome+=.003*ga(a,0,.026)*ga(y,.25,.05)
  return dome
 def point(self,x,y,extra=0):
  return v(x,self.cy-self.front(x,y)-extra,self.z0+y*self.h)
 def surface(self,a,y,extra=0):
  r,f,b=np.moveaxis(self.widths(y),-1,0);x=r*sin(a);fr=cos(a)
  yy=np.where(fr>=0,self.cy-self.front(x,y),self.cy-b*fr)
  return v(x+extra*sin(a),yy-extra*fr,self.z0+y*self.h)
 def fullhead(self,M,basep,basef,bids,angles,ctr):
  p=list(basep);f=list(basef);N=128
  # 3 independent neck->jaw transition rings follow real cut boundary then
  # conform to independent cranial meridians. The seam is shared by index.
  ring0=basep[bids];prev=list(bids)
  for t in [.27,.59,1.]:
   q=self.surface(angles,np.zeros_like(angles)+.003)
   q=(1-t)*ring0+t*q
   # underjaw transitions smoothly to rounded face-neck contour
   q[:,2]=ring0[:,2]+t*(self.z0+.003*self.h-ring0[:,2])
   cur=list(range(len(p),len(p)+len(q)));p.extend(q)
   for i in range(len(prev)):j=(i+1)%len(prev);f.append([prev[i],prev[j],cur[j],cur[i]])
   prev=cur
  # change angular sample count only once at lower jaw, away from face features
  a=wheel(N);q=self.surface(a,np.full(N,.025));cur=list(range(len(p),len(p)+N));p.extend(q)
  # angular zipper triangles connecting irregular neck loop to regular mesh;
  # preserve the continuous skin surface rather than overlaying a disconnected mask.
  A=np.r_[angles,angles[0]+2*pi];B=np.r_[a,2*pi];i=j=0
  while i<len(prev) or j<N:
   ii=i%len(prev);jj=j%N;an=A[i+1] if i<len(prev) else 1.e9;bn=B[j+1]if j<N else 1.e9
   if an<bn:f.append([prev[ii],prev[(i+1)%len(prev)],cur[jj]]);i+=1
   else:f.append([prev[ii],cur[(j+1)%N],cur[jj]]);j+=1
  prev=cur;startface=len(basep)
  for y in np.linspace(.04,.998,82):
   q=self.surface(a,np.full(N,y));cur=list(range(len(p),len(p)+N));p.extend(q)
   for i in range(N):j=(i+1)%N;f.append([prev[i],prev[j],cur[j],cur[i]])
   prev=cur
  apex=len(p);p.append(self.surface(np.array(0.),np.array(1.)))
  for i in range(N):f.append([prev[i],prev[(i+1)%N],apex])
  p=np.asarray(p);col=face_color(self.d,p)
  idx=np.arange(len(p))>=startface
  yn=np.clip((p[idx,2]-self.z0)/self.h,0,1)
  front=sm(self.cy+.01,self.cy-.03,p[idx,1])
  c=face_color(self.d,p[idx],yn,p[idx,0]);col[idx]=mix(col[idx],c,front[:,None])
  M.section('Anatomy • integrated CC0 body and original head')
  M.addpoly(p,f,col,1)
  return p,f
 def rail(self,M,x,y,r,c,extra=.001,kind=1):
  M.tube(self.point(x,y,extra),np.maximum(.00005,r),c,kind,8)
 def patch(self,M,x,up,lo,c,extra=.001,rows=7,kind=1):
  t=lin(rows)[:,None];y=lo*(1-t)+up*t
  ex=extra(t)if callable(extra)else extra
  M.patch(self.point(x,y,ex),c,kind,False)
 def features(self,M):
  d=self.d;p=self.p;h=self.h;w=self.w
  for side in [-1,1]:
   M.section('Face • eye, lids, brow '+str(side))
   t=lin(84);s=sin(pi*t).clip(0,1);inner=.015*(w/.082);ew=.041*(w/.082)*p['eye'];x=side*(inner+ew*t)
   sl=p['eyeslope']*.12*(t-.5)
   mid=.485+.012*(t-.5)+sl
   up=mid+(.044 if d['stage']=='child' else .039)*p['eye']*s**.86
   lo=mid-(.032 if d['stage']=='child' else .027)*p['eye']*s**.83
   b=lin(31)[:,None];yy=lo*(1-b)+up*b
   dep=.0006+.0017*s+.0024*sin(pi*b)*s
   q=self.point(x,yy,dep)
   irx=inner+ew*.56;iry=.485
   rr=np.hypot(abs(x)-irx,(yy-iry)*h)
   iris_r=ew*(.28 if d['stage']=='child' else .27)
   white=grad('d7baa3','fff0d9',sm(.94,.31,b)+0*x)
   iris=grad('3a281f','9d5b2a',sm(.006,-.008,(yy-iry)*h))
   iris=mix(iris,rgb('231e20'),sm(iris_r*.58,iris_r*.48,rr)[...,None])
   iris=mix(iris,rgb('302021'),sm(iris_r*.83,iris_r,rr)[...,None])
   c=mix(white,iris,sm(iris_r*1.03,iris_r*.91,rr)[...,None])
   c=mix(c,rgb('fff8e5'),sm(.0022,.0013,np.hypot(abs(x)-irx+.0024,(yy-iry)*h-.0030))[...,None])
   c=mix(c,rgb('f7dca5'),sm(.0014,.0006,np.hypot(abs(x)-irx-.0038,(yy-iry)*h+.0024))[...,None])
   M.patch(q,c,3,False,side<0)
   # crisp tapered lash edge, sculpted lid hood, lower lid anatomical crease
   hood=up+.015*s**.65
   self.patch(M,x,hood,up-.001,grad(d['skin'],'d08957',s*.10),lambda b:.0008+.0028*(1-b)*s,7)
   self.patch(M,x,up+.007*s**.55,up-.003*s**.6,'2f2329',lambda b:.0015+.003*s,6,3)
   self.rail(M,x,lo+.002*s,.0005*s**.4,'6b3e32',.0019+.0018*s,3)
   self.rail(M,x,lo-.007*s,.00065*s**.6,'d49265',.0011+.001*s,1)
   # role-specific brow angle and volume
   bx=side*(inner-.002+(ew+.004)*t);by=up+.046+.012*sin(pi*t)+p['brow']*.040*(t-.5)
   by+=(-.012 if d['costume']=='royal' else .003)*t
   wide=(.006+.008*sin(pi*t)**.9)*s**.47
   self.patch(M,bx,by+wide,by-wide,d['hair'],.0019,9,1)
  M.section('Face • sculpt details mouth and nose')
  t=lin(78);a=t*2-1;s=sin(pi*t).clip(0,1)
  # nasal alae rails, subtle highlights and nostrils on actual curved skin
  for side in [-1,1]:
   x=side*(.0065+.0092*p['nosew']*t);yy=.313+.008*s-.001*t
   self.rail(M,x,yy,.0009*s**.7,'5d332b',.00085,3)
   self.rail(M,side*(.0141+.0024*p['nosew']*s),.342-.029*t,.00055*s,'9e5540',.00072)
  self.rail(M,-.003+.006*t,.348+.003*s,.00065*s,'f3b584',.00095,3)
  # young mouth subtle asymmetric smile or stern line from individual design
  x=a*w*.33*p['mouth'];mid=.220+.005*a*a+(p['brow']+.02)*.040*a*a
  upper=mid+.014*p['lip']*s*(.75+.32*ga(abs(a),.25,.22));lower=mid-.021*p['lip']*s
  lipbase=grad('884b3b','b66e50',s*.43)
  self.patch(M,x,upper,mid,lipbase,lambda b:.0008+.0013*sin(pi*b)*s,9)
  self.patch(M,x,mid,lower,grad('ab5d46','d08762',s*.42),lambda b:.0007+.0014*sin(pi*b)*s,9)
  self.rail(M,x,mid-.0006,.00045*s,'63332c',.0021+.0007*s,3)
  self.rail(M,x*.42,.209+.002*s,.0005*s,'e59a69',.0025)
  if d['stage'] in ['mature','elder']:
   for side in [-1,1]:
    x=side*(.020+.014*t);yy=.36-.15*t
    self.rail(M,x,yy,.00035*s,'945640',.0005)
    self.rail(M,side*(.024+.025*t),.506-.010*s,.0004*s,'9d5d48',.0007)
  if d['hair_style'] in ['part','receding','bald_fringe','healer_bun']:
   for side in [-1,1]:
    x=side*(.002+.024*t);mid=.252+.005*s-.020*t
    self.patch(M,x,mid+.018*s,mid-.009*s,d['hair'],.0022,8)
  # sculpted pinnae side/back, no floating ornaments
  for side in [-1,1]:
   M.section('Face • ear '+str(side))
   center=np.array([side*self.w*.95,self.cy+.009,self.z0+self.h*.48])
   M.ball(center,[.012*(self.w/.08),.017,.030*self.h/.23],self.d['skin'],1,n=24,m=17)
   a=lin(32);angle=2*pi*a
   path=center+v(side*(.005+.004*cos(angle)),.010*sin(angle),.024*cos(angle)*self.h/.23)
   M.tube(path,.0017,'9a563d',1,7,normal=(1,0,0),loop=True)
   M.ball(center+[side*.009,-.007,-.002],[.004,.007,.009],'8d4c39',1,n=18,m=13)
 def hair(self,M):
  d=self.d;style=d['hair_style'];hair=d['hair'];stretch=1.0
  M.section('Hair • sculpted scalp and layered locks')
  a=wheel(128);fr=cos(a)
  # Hairline forms asymmetric front fringe and natural nape. No bulb spheres.
  base=.55+.21*sm(-.15,.95,fr)
  if style=='prince':base+=.021*sin(2*a)-.017*ga(a,.43,.38)
  elif style in ['fringe','tuft']:base-=.055*ga(a,.22,.47)+.03*ga(a,6.0,.39)
  elif style=='crop':base+=.040
  elif style=='pigtails':base+=.025*cos(2*a)
  t=lin(55)[:,None];yy=base*(1-t)+.997*t
  thickness=.0030+.0092*sin(pi*t)**.7
  if style in ['crop','neat','farmer']:thickness*=.65
  p=self.surface(a,yy,thickness)
  hairwaves=.13*ga(sin(a*12+5*t),.90,.53)*sin(pi*t)**.47
  c=grad(hair,'604b42',hairwaves+.09*sin(a)[None,:]**2)
  M.patch(p,c,1)
  # Broad sculpted swept locks as lens-shaped surface strips following cap.
  locks={
   'prince':[(.05,.88,.90,.71,.23),(.05,.94,1.27,.72,.24),(.10,.975,1.74,.65,.24),(-.15,.92,-1.08,.69,.21),(-.11,.965,-1.50,.67,.21),(1.1,.93,2.45,.61,.24),(-1.0,.94,-2.61,.59,.23)],
   'quiff':[(.15,.88,1.30,.66,.27),(.05,.94,-1.20,.69,.22),(.15,.95,1.73,.65,.25),(-.80,.91,-2.45,.56,.22),(.9,.90,2.47,.57,.25)],
   'fringe':[(-.30,.93,-.24,.65,.20),(.0,.955,.42,.65,.21),(.25,.93,.91,.68,.23),(-.62,.93,-1.55,.64,.26),(.55,.94,1.85,.59,.23)],
   'tuft':[(.0,.91,-.60,.64,.24),(-.1,.96,-1.1,.69,.20),(.07,.96,.48,.65,.20),(.28,.96,1.25,.63,.23),(-.5,.91,-1.8,.52,.23)],
  }.get(style,[(-.2,.94,-1.4,.72,.22),(.2,.94,1.4,.70,.22),(.4,.97,2.4,.63,.22),(-.4,.97,-2.4,.63,.22)])
  for i,(a0,y0,a1,y1,wd) in enumerate(locks):
   t=lin(38)[:,None];u=lin(13)[None,:]*2-1
   aa=a0+(a1-a0)*sm(0,1,t)+wd*u*(sin(pi*t)**.5+.025)
   yy=y0+(y1-y0)*t +.028*abs(u)*sin(pi*t)
   aa=aa+ .075*sin(pi*t)*u
   rad=.004+.0098*sin(pi*t)**.60*np.sqrt(np.clip(1-u*u,0,1))
   if style in ['crop','neat','farmer']:rad*=.69
   q=self.surface(aa,yy,rad)
   c=grad(hair,'715044',.16*ga(u,-.3,.25)*sin(pi*t)**.8+.08*ga(u,.55,.25)*sin(pi*t)**.9)
   M.patch(q,c,1,False)
  if style=='pigtails':
   for side in [-1,1]:
    # joined braided locks following nape, thick woven shape taper, cloth ribbon ties.
    t=lin(62);path=v(side*(self.w*.81+.022*sin(pi*t)),self.cy+.045+.046*t,self.z0+self.h*.61-.18*t)
    rr=.013*(1-.52*t);M.tube(path,rr,d['hair'],1,14,normal=(0,-1,0))
    # braid ridge spirals
    for j in range(3):
     angle=2*pi*(t*7+j/3);line=path+v(rr*.55*cos(angle),rr*.72*sin(angle),0*t)
     M.tube(line,rr*.39,grad(d['hair'],'78543b',.07+.09*cos(angle)**2),1,9)
    ring(M,path[-5],[0,0,1],.008,.003,'963d2e',1,n=28,k=7)
  if style in ['roadwrap','hood']:
   # cloth hood wraps behind ears, separate open-faced shell w/ woven bands
   M.section('Hair • travel headcloth')
   a=wheel(120);base=.52+.25*sm(-.10,.92,cos(a));t=lin(45)[:,None];yy=base*(1-t)+.995*t
   rad=.013+.006*sin(pi*t)**.8;cloth=self.d['palette'][1]
   q=self.surface(a,yy,rad);c=grad(cloth,'b4a58c',.09*sin(pi*t)**.7+.08*ga(sin(a*5),.8,.6))
   M.patch(q,c,1)
   for j in [0,.055,.11]:
    yy=base+j;curve=self.surface(a,yy,.0147)
    M.tube(curve,.0024,grad(cloth,'c8a67d',.24),1,8,loop=True,normal=(0,0,1))
def patch_from_body(M,p,faces,n,mask,name,col,offset=.008,fold=.004,mode=1):
 sel=[f for f in faces if mask(np.mean(p[np.asarray(f)],axis=0))]
 if not sel:raise RuntimeError('empty garment patch '+name)
 used=sorted(set(i for f in sel for i in f));mp={i:j for j,i in enumerate(used)};q=p[used];nn=n[used]
 # positive normal offset. Gentle handloom folds break body contours rather than paint skin.
 factor=offset+fold*(.5+.5*sin(q[:,2]*43+q[:,1]*21+3*sin(q[:,0]*16)))**2
 pp=q+nn*factor[:,None]
 cc=grad(col,'c8ab77',.04+.04*sin(q[:,2]*6)**2)
 M.section(name);M.addpoly(pp,[[mp[i]for i in f]for f in sel],cc,mode)
 return pp,sel
def radii(p,z,window=.035,xlim=None,pad=.02):
 q=p[abs(p[:,2]-z)<window]
 if xlim is not None:q=q[abs(q[:,0])<xlim]
 if len(q)<5:
  near=np.argsort(abs(p[:,2]-z))[:max(7,min(35,len(p)))];q=p[near]
 cy=(q[:,1].min()+q[:,1].max())*.5
 rx=max(abs(q[:,0]))+pad;ry=max(abs(q[:,1]-cy))+pad
 # Guarantee envelope covers source points rather than fitting arbitrary tube.
 factor=max(1,np.max(np.hypot(q[:,0]/rx,(q[:,1]-cy)/ry)))
 return rx*factor,ry*factor,cy
def ring_surface(M,p,zs,colour,pad=.04,fold=.012,name='Cloth',hem=False,radius_extra=0):
 a=wheel(96)[None,:];t=lin(len(zs))[:,None];rows=np.array([radii(p,z,.045,pad=pad)for z in zs])
 rx,ry,cy=np.moveaxis(rows[:,None,:],-1,0)
 # pleats and gravity folds grow toward hem, no negative offsets into skin
 foldamp=fold*(.35+.65*(1-t));r=radius_extra+foldamp*(.5+.5*cos(a*11+1.1*t+sin(a*3)))**1.8
 q=v((rx+r)*sin(a),(ry+r)*-cos(a)+cy,np.asarray(zs)[:,None]+.0025*sin(a*7)*((1-t)**3))
 tone=.045+.065*ga(sin(a*11+1.1*t+sin(a*3)),.80,.46)
 c=grad(colour,'e6c294',tone)
 M.section(name);M.patch(q,c,1)
 return q
def loop_band(M,q,color,width=.007,yoff=.000):
 # Thick actual border on a ring, not a disconnected strip image.
 center=q.mean(0);r=unit(q-center);r[:,2]=0
 p=q+r*.0015
 M.tube(p,width,color,2,7,normal=(0,0,1),flatten=.66,loop=True)
def surface_y(p,x,z,front=True):
 q=p[(abs(p[:,0]-x)<.033)&(abs(p[:,2]-z)<.037)]
 if not len(q):q=p[np.argsort((p[:,0]-x)**2+(p[:,2]-z)**2)[:10]]
 return (q[:,1].min() if front else q[:,1].max())
def body_garments(M,d,p,faces,j):
 N=normals(p,faces)
 # actual stored CC0 cage, outward normal consistency
 H=d['height'];hip=j['joint-pelvis'][2];shoulder=j['joint-l-shoulder'][2];neck=j['joint-neck'][2]
 sw=abs(j['joint-l-shoulder'][0]);knee=j['joint-l-knee'][2];ankle=j['joint-l-ankle'][2]
 pal=d['palette'];sty=d['costume']
 waist=hip+.055*H
 if sty=='farmer':waist=hip+.047*H
 if sty=='child_frock':waist=hip+.08*H
 # loose cloth topology around legs, independently shaped from actual body silhouette;
 # Karthik's full trousers and the adult roles use a tailored drape under their tunic.
 pant_lo=ankle+.023*H
 if sty in ['farmer','boy','athlete']:pant_lo=knee-.070*H
 if sty=='child_frock':pant_lo=knee-.075*H
 pants=pal[0] if sty=='royal' else pal[1]
 def leg_mask(c):return pant_lo<c[2]<waist+.02*H and abs(c[0])<H*.35
 delta=.015 if sty=='royal' else .023
 pp,sel=patch_from_body(M,p,faces,N,leg_mask,'Wardrobe • physically separated leg fabric',pants,delta,.009 if sty=='royal'else .015)
 # Torso cloth sleeve line follows body A-pose actual surfaces, tangent-based
 # shoulder opening and neckline cut. Garment top individually varied in length.
 sleeve={'royal':.115,'follower':.13,'student':.12,'athlete':.085,'boy':.12,'child_frock':.13,'traveller':.18,'farmer':.10,'attendant':.13,'messenger':.145}[sty]*H
 sleeve_cut=shoulder-sleeve
 if sty=='athlete':sleeve_cut=shoulder-.055*H
 upperlo=waist-.016
 def topmask(c):
  x,y,z=c;ax=abs(x)
  if z<upperlo or z>neck+.008:return False
  maxneck=neck-.045*H+.048*H*sm(.028*H,.070*H,ax)
  if z>maxneck:return False
  # arm part away from torso, cut above elbow; near-shoulder seam has real geometry
  if ax>sw*.96 and z<sleeve_cut:return False
  return True
 pp,sel=patch_from_body(M,p,faces,N,topmask,'Wardrobe • tailored collar and sleeves',pal[0],.0095,.007)
 # gravity-driven tunic skirt over hip, flared hem actual continuous ring
 hem=hip-.115*H
 if sty=='royal':hem=hip-.16*H
 if sty=='child_frock':hem=knee+.035*H
 if sty=='farmer':hem=hip-.025*H
 if sty=='athlete':hem=hip+.005*H
 if sty=='boy':hem=hip-.07*H
 if sty=='traveller':hem=hip-.20*H
 if sty=='messenger':hem=hip-.12*H
 if sty=='student':hem=hip-.11*H
 zs=np.linspace(hem,waist+.005,27)
 # ring shell derived from physical limb and hip hull; torso top connected at belt covered seam
 q=ring_surface(M,p,zs,pal[0],pad=.022 if sty!='child_frock' else .051,fold=.008 if sty=='royal' else .014,name='Wardrobe • flared continuous woven tunic')
 border=pal[1] if sty=='royal' else pal[2]
 M.section('Wardrobe • hem woven border')
 loop_band(M,q[0],border,.0035 if H>1.4 else .003)
 loop_band(M,q[2],border,.0025)
 # Actual fitted belt, three soft concentric trim rows
 q=ring_surface(M,p,np.linspace(waist-.018,waist+.021,9),pal[1] if sty!='royal' else '80503a',pad=.033,fold=.005,name='Wardrobe • fitted cloth belt')
 M.section('Wardrobe • belt woven edging');loop_band(M,q[0],border,.0028);loop_band(M,q[-1],border,.0028)
 # Neckline band. Front dips naturally, use extracted body sample envelope.
 az=wheel(72);z=neck-.035*H-.014*H*sm(-.3,.9,cos(az));rx=.040*H;yy=[];xx=rx*sin(az)
 for i,x in enumerate(xx):
  yy.append(surface_y(p,x,z[i],front=cos(az[i])>=0))
 q=v(xx,np.array(yy)-.006*cos(az),z)
 # Smooth nearest cross-section samples; avoid sharp step edges
 for _ in range(3):q=(np.roll(q,1,axis=0)+2*q+np.roll(q,-1,axis=0))/4
 M.section('Wardrobe • collar embroidery');M.tube(q,.0037,border,2,8,normal=(0,0,1),loop=True)
 if sty=='royal':
  # individually authored royal shoulder gold plates: real body-contact surfaces,
  # articulated shells over white tunic and sculpted breast trim. Not weapons.
  for side in [-1,1]:
   def mask(c):
    x,y,z=c;return side*x>sw*.63 and z>shoulder-.060*H and z<neck+.006 and side*x<sw*1.30
   try:
    patch_from_body(M,p,faces,N,mask,'Royal • curved shoulder gold plate '+str(side),'b98a3d',.025,.009,2)
   except RuntimeError:pass
  # elegant gold trim along torso panel, from shoulder around upper chest.
  M.section('Royal • embossed chest piping')
  for side in [-1,1]:
   t=lin(52);x=side*(sw*.80-(sw*.80-.032)*t);z=shoulder+.010-.21*t
   y=np.array([surface_y(p,xx,zz,True)for xx,zz in zip(x,z)])-.020
   y=(np.roll(y,1)+2*y+np.roll(y,-1))/4;y[0]=y[1];y[-1]=y[-2]
   M.tube(v(x,y,z),.0038,'d4a548',2,9)
  # lion seal on actual belt front, layered embossed organic relief
  M.section('Royal • lion seal clasp')
  y=surface_y(p,.025,waist,True)-.045;C=np.array([.025,y,waist+.001])
  M.ball(C,[.032,.008,.029],'9b692a',2,n=48,m=19)
  ring(M,C+[0,-.005,0],(0,-1,0),.026,.0032,'f1bd55',2,n=48,k=9)
  for i in range(12):
   a=2*pi*i/12;pos=C+[.021*sin(a),-.009,.021*cos(a)]
   M.ball(pos,[.007,.005,.009],'cb9846',2,n=16,m=9)
  M.ball(C+[0,-.016,0],[.014,.007,.016],'eeaf4f',2,n=23,m=15)
  for s in [-1,1]:
   M.ball(C+[s*.008,-.020,.008],[.004,.003,.003],'4c3121',1,n=14,m=7)
  M.ball(C+[0,-.026,-.004],[.006,.004,.004],'7f4c24',2,n=16,m=9)
  # ceremonial signet worn on actual right hand ring digit (geometry from hand joint)
  name='joint-r-finger-4-1';f=j.get(name)
  if f is not None:
   g=j.get('joint-r-finger-4-2',f+np.array([0,0,-.035]));axis=unit(g-f);mid=f+.23*(g-f)
   M.section('Royal • right signet ring');ring(M,mid,axis,.0085,.0018,'d8ae57',2,n=32,k=8)
   M.ball(mid+[0,-.010,0],[.006,.0035,.007],'ae7933',2,n=20,m=11)
 if sty in ['follower','student','traveller','farmer','messenger','attendant']:
  # real diagonal fabric strip follows body front and back. Narrow straps or towel
  # authored according to the specific role, not one generic hero costume.
  t=lin(46);sgn=-1 if sty in ['messenger','traveller','farmer'] else 1
  x=sgn*(sw*.84-(sw*.84+sw*.52)*t);z=shoulder+.010-(shoulder-waist+.012)*t
  y=np.array([surface_y(p,xx,zz,True)for xx,zz in zip(x,z)])-.025
  for _ in range(4):y[1:-1]=(y[:-2]+2*y[1:-1]+y[2:])/4
  path=v(x,y,z)
  wid={'follower':.075,'student':.083,'traveller':.090,'farmer':.104,'messenger':.051,'attendant':.047}[sty]*H/1.7
  u=lin(18)[None,:]-.5;sidev=unit(np.cross(np.gradient(path,axis=0),[0,-1,0]))
  q=path[:,None,:]+u[...,None]*wid*sidev[:,None,:]
  q[:,:,1]-=.008*cos(6*pi*u)*(sin(pi*t)[:,None]**.7)
  M.section('Wardrobe • role-specific shoulder fabric');M.patch(q,grad(pal[2],pal[1],.09+.07*cos(6*pi*u+2*t[:,None])**2),1,False)
  for k in [0,-1]:M.tube(q[:,k],.0023,pal[1],1,7)
  if sty=='messenger':
   # small leather scroll satchel, sculpted flap and brass clasp
   C=path[-1]+[sgn*-.025,-.019,-.044]
   M.section('Envoy • travel satchel');M.ball(C,[.061,.021,.057],pal[1],1,n=34,m=24)
   M.ball(C+[0,-.016,.014],[.053,.014,.033],pal[0],1,n=32,m=17)
   M.ball(C+[0,-.030,-.003],[.010,.005,.008],pal[2],2,n=18,m=10)
 if sty=='child_frock':
  # small discrete embroidered flower-shaped stitches on dress, no exposed body.
  M.section('Wardrobe • hand-sewn flower decorations')
  for x,z in [(0,waist-.12),(-.045,waist-.16),(.047,waist-.19),(-.020,waist-.25),(.055,waist-.28)]:
   C=np.array([x,surface_y(p,x,z,True)-.050,z]);rx=.006
   for a in wheel(5):M.ball(C+[rx*sin(a),0,rx*cos(a)],[.0032,.0016,.0032],'e3bf77',1,n=12,m=8)
   M.ball(C,[.0031,.0018,.0031],pal[2],1,n=12,m=8)
 return {'waist':waist,'hem':hem,'ankle':ankle,'shoulder':shoulder}
def build_character(role):
 d=D[role];M=NativeMesh();P,F,j,morphs=read_body(d)
 # Anatomical neck plane from actual CC0 joints. Move cut above joint neck but
 # below lowest jaw surface; custom head above is connected to the actual cut ring.
 cut=j['joint-neck'][2]+d['height']*.005
 p,f,bids,a,ctr=clip_body(P,F,cut)
 # Keep desired crown height with true anatomical face length; independently authored
 # head length starts just above neck. If source body is short-headed, extend only skull.
 crown=d['height'];faceh=d['height']/d['heads']
 z0=max(cut+.006,crown-faceh)
 face=Face(d,z0,ctr[1]);face.h=crown-z0
 bp,bf=p.copy(),list(f)
 integ,ifaces=face.fullhead(M,p,f,bids,a,ctr)
 face.features(M);face.hair(M);clo=body_garments(M,d,bp,bf,j)
 M.join();assert np.isfinite(M.p).all() and np.isfinite(M.c).all()
 return M,d,j,morphs,clo,face
def write_asset(role,M,d,j,morphs,clo,face):
 o=OUT/role;o.mkdir(exist_ok=True)
 # preserve native per-component polygon cages as actual editable Blender polygon topology.
 np.savez_compressed(o/'geometry.npz',p=M.p.astype(np.float32),tri=M.t.astype(np.int32),c=M.c.astype(np.float32))
 rec=dict(role=role,design=d,morphs=morphs,sections=M.obj,polygons=M.poly,joints={k:v.tolist()for k,v in j.items() if k.startswith('joint-')},geometrySHA=hashlib.sha256(M.p.tobytes()+M.t.tobytes()).hexdigest(),counts=dict(vertices=int(len(M.p)),triangles=int(len(M.t)),nativePolygons=len(M.poly),quads=sum(len(f)==4 for f in M.poly)),bounds=[M.p.min(0).tolist(),M.p.max(0).tolist()],neck_plane=face.z0,garment=clo,scope='Authentic candidate native geometry; no user approval. Pose/finger/cloth/mouth dynamic validation required.')
 (o/'native.json').write_text(json.dumps(rec,indent=1))
 return o,rec
def render_sheets(role,M,d,face,o,quality=1):
 from PIL import ImageDraw,ImageFont
 fnt='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';regular='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
 W,H=520,760;sheet=Image.new('RGB',(4*W,875),'#1b2630');Dra=ImageDraw.Draw(sheet)
 title=ImageFont.truetype(fnt,32);small=ImageFont.truetype(regular,20)
 Dra.text((25,20),d['label'].upper()+' | ORIGINAL NATIVE CHARACTER CANDIDATE',font=title,fill='#ffdbb1')
 Dra.text((25,60),'Canon-aware individual sculpt • independent anatomy • actual C++ camera renders • approval pending',font=small,fill='#c8d1d1')
 p=M.p;lo,hi=p.min(0),p.max(0);height=(hi[2]-lo[2])*1.09;ctr=(lo+hi)*.5;ctr[0]=0
 for k,(a,l)in enumerate(zip([0,45,90,180],['FRONT','THREE-QUARTER','PROFILE','BACK'])):
  img=view(M,a,target=ctr,h=height,w=W,H=H,s=quality,dist=height*2.05);sheet.paste(img,(k*W,95));Dra.text((k*W+17,850),l,font=small,fill='white')
 sheet.save(o/'four_view.jpg',quality=95,subsampling=0)
 w,h=720,800;out=Image.new('RGB',(2*w,h+85),'#1b2630');draw=ImageDraw.Draw(out)
 draw.text((20,18),d['label']+' • facial anatomy close-up',font=title,fill='#ffdbb1')
 for i,a in enumerate([0,42]):
  look=[0,face.cy,face.z0+face.h*.50]
  img=view(M,a,target=look,h=face.h*1.53,w=w,H=h,s=quality,dist=face.h*2.8,bg=1);out.paste(img,(i*w,66))
 out.save(o/'face_views.jpg',quality=95,subsampling=0)
 # exact independent hand close-up from real MakeHuman articulated joint source
if __name__=='__main__':
 role=sys.argv[1];M,d,j,morphs,clo,face=build_character(role);o,rec=write_asset(role,M,d,j,morphs,clo,face);render_sheets(role,M,d,face,o);print(role,rec['counts'],rec['geometrySHA'],rec['bounds'],flush=True)
