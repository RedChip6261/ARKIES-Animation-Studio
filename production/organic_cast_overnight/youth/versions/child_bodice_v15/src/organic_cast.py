"""Original per-role organic quad construction, independently authored meridians.
CC0 MakeHuman body cages are morph-selected per design; no Krishna body/face copied.
Native source quad data is retained for Blender, actual C++ raster used for review.
"""
from form import *
from designs import D
from collections import defaultdict,Counter
import hashlib,struct,os
from scipy.spatial import cKDTree
ROOT=Path(__file__).parent.parent
OUT=Path(os.environ.get("CAST_OUT",str(ROOT/"output")));OUT.mkdir(parents=True,exist_ok=True)
class NativeMesh(Mesh):
 def __init__(self):super().__init__(); self.poly=[]; self.cloth_anchors={}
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
 V=np.array(V,float);Vbase=V.copy()
 st=d['stage'];sex=d['sex'];eth=d['eth']
 young=1 if st in ['young','adult'] else .62 if st=='mature' else .82 if st=='teen' else 0
 child=1 if st=='child' else .18 if st=='teen' else 0
 old=.38 if st=='mature' else 0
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
 if st=='child':
  # The CC0 mixed child targets pinch the lateral little toes and cross at
  # inner pelvis. Actual OVM BVH identified contact areas z=.008-.012,
  # x=+/- .154 and z=.567-.581,x=+/- .002. Preserve age anatomy and foot size,
  # repair tiny local mesh folds by fitting original topology in child space.
  orig=np.column_stack([Vbase[:,0],-Vbase[:,2],Vbase[:,1]])
  for side in [-1,1]:
   mask=(P[:,2]<.060)&(side*P[:,0]>.055)
   m=np.array([i for i in ids if mask[i]],int)
   if len(m)>20:
    A=np.column_stack((orig[m],np.ones(len(m))))
    coeff=np.linalg.lstsq(A,P[m],rcond=None)[0]
    approx=np.column_stack((orig,np.ones(len(orig))))@coeff
    t=sm(0.045,0.018,P[:,2])*sm(-.065,-.091,P[:,1])*sm(.112,.145,side*P[:,0])
    # Toe geometry only; don't move unaffected ankle or foot.
    t*=mask
    P+=(.96*t[:,None])*(approx-P)
  # Use original template side orientation to separate opposing crotch skin
  # without widening the entire pelvis or changing child proportions.
  sep=.0065*ga(P[:,2],.572,.042)*ga(np.abs(P[:,0]),0,.025)*ga(P[:,1],.038,.028)
  P[:,0]+=np.sign(Vbase[:,0])*sep
  # Independently relax the small front torso region in true connected child
  # topology. Remove localized inherited adult contour, leave face and limb
  # geometry, skeleton helpers and garment/skirt identity unchanged.
  bodyids=np.array(ids);q0=P.copy();x,y,z=q0.T
  w=sm(.788,.817,z)*sm(.927,.901,z)*sm(.088,.065,abs(x))*sm(-.024,-.055,y)
  wbody=np.zeros(len(P));wbody[bodyids]=w[bodyids];w=wbody
  # Harmonic redistribution of dense front topology maintains a regular
  # continuous woven silhouette rather than tightly tracing tiny loops.
  adj=defaultdict(set)
  for face in groups['body']:
   for i,j in zip(face,face[1:]+face[:1]):adj[i].add(j);adj[j].add(i)
  active=np.where(w>.04)[0]
  for k in range(32):
   qq=P.copy()
   for i in active:
    n=np.array(sorted(adj[i]));P[i,[0,2]]+=.40*w[i]*(qq[n][:,[0,2]].mean(0)-qq[i,[0,2]])
  x,y,z=P.T
  center=np.interp(z,[.78,.80,.82,.84,.86,.88,.90,.92,.94],[-.087,-.089,-.089,-.088,-.084,-.079,-.074,-.067,-.060])
  target=center+.028*(x/.080)**2
  P[:,1]=q0[:,1]*(1-w)+target*w

 joints={}
 for name in groups:
  if name.startswith('joint-') or name.startswith('helper-'):
   ids2=list(set(i for f in groups[name]for i in f))
   if ids2:joints[name]=P[ids2].mean(0)
 # Rest pose from actual shoulder and elbow joint locations, transform fingers and
 # skin together. Blend over shoulder/elbow instead of disconnected caps.
 initial=P.copy();arm_membership=np.zeros(len(P))
 for side,s in [('l',1),('r',-1)]:
  sh=joints[f'joint-{side}-shoulder'];el=joints[f'joint-{side}-elbow'];wr=joints[f'joint-{side}-hand']
  # Handle MakeHuman sign explicitly.
  assert sh[0]*s>0,(side,sh)
  a=rot_y=np.deg2rad(s*(d.get('arm_drop',26) if st!='child' else 12))
  R=np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
  sig=sm(abs(sh[0])*.82,abs(sh[0])*1.40,s*initial[:,0]) * sm(sh[2]+.13,sh[2]+.045,initial[:,2]) * sm(.45*d['height'],.52*d['height'],initial[:,2])
  arm_membership=np.maximum(arm_membership,sig)
  # shoulder region is wide; maintain torso skin when arm moves.
  mask=sig[:,None];p=(initial-sh)@R.T+sh;P+=mask*(p-initial)
  el1=(el-sh)@R.T+sh
  ax=(el-sh)/np.linalg.norm(el-sh); ff=sm(np.linalg.norm(el-sh)*.83,np.linalg.norm(el-sh)*1.16,(initial-sh)@ax)
  ff*=sig
  b=np.deg2rad(d.get('elbow_flex',34 if side=='r' else 32) if st!='child' else 25)
  R2=np.array([[1,0,0],[0,cos(b),-sin(b)],[0,sin(b),cos(b)]])
  P+=(ff[:,None])*((P-el1)@R2.T+el1-P)
  for name in list(joints):
   p0=joints[name]
   if name.startswith('joint-'+side+'-') and any(x in name for x in ['shoulder','elbow','hand','finger']):
    if 'shoulder' in name:continue
    p1=(p0-sh)@R.T+sh
    if not 'elbow' in name:p1=(p1-el1)@R2.T+el1
    joints[name]=p1
 # normalize foot contact
 zmin=P[ids,2].min();P[:,2]-=zmin
 for name in joints:joints[name][2]-=zmin
 F=groups['body'];return P,F,joints,targets,arm_membership
def clip_body(P,F,zcut,arm):
 # Clip original connected anatomical cage at a plane through upper neck, so
 # independent face/head can be bridged onto exact body boundary.
 points=[];faces=[];index={};aw=[]
 def idx(p,w):
  k=tuple(np.round(p,8))
  if k not in index:index[k]=len(points);points.append(np.array(p));aw.append(w)
  return index[k]
 for f in F:
  ps=P[np.asarray(f)];ws=arm[np.asarray(f)];res=[]
  for i,a in enumerate(ps):
   b=ps[(i+1)%len(ps)];inside=a[2]<=zcut;ib=b[2]<=zcut
   if inside:res.append((a,ws[i]))
   if inside!=ib:
    t=(zcut-a[2])/(b[2]-a[2]);q=a+(b-a)*t;q[2]=zcut;res.append((q,ws[i]+t*(ws[(i+1)%len(ws)]-ws[i])))
  if len(res)>2:
   fi=list(dict.fromkeys(idx(q,w)for q,w in res))
   if len(fi)>2:faces.append(fi)
 points=np.asarray(points);bids=np.where(abs(points[:,2]-zcut)<1.e-7)[0]
 # ring ordered from actual intersection points, projected angle around neck axis
 if len(bids)<12:raise RuntimeError(f'invalid neck cut with {len(bids)} points')
 ctr=points[bids].mean(0);a=np.mod(np.arctan2(points[bids,0]-ctr[0],-(points[bids,1]-ctr[1])),2*pi)
 order=np.argsort(a);bids=bids[order];a=a[order]
 return points,faces,bids,a,ctr,np.asarray(aw)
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
  self.d=d;self.p=d['face'];self.z0=z0;self.cy=cy-.010
  self.h=d['height']/d['heads'];self.w=self.p['width']/2*(d['height']/1.70)**.18;self.dep=self.p['depth']/2*(d['height']/1.70)**.15
  if d['stage']=='child':self.w*=.98;self.dep*=.93
  # Individual jaw, cheek and chin controls, with front and rear skull depths.
  rows=np.array([[0,.54,.57,.38],[.028,.58,.73,.47],[.07,.66,.88,.56],[.13,.76,.94,.66],[.22,.86,.91,.75],[.33,.91,.92,.86],[.43,.99,.95,.93],[.53,1,.91,.98],[.64,.98,.93,1.02],[.75,.95,.90,1.04],[.85,.82,.78,.97],[.93,.60,.60,.77],[.98,.31,.29,.44],[1.0,.006,.009,.012]])
  # Preserve individual differences, but moderate extreme morph interactions:
  # old triangular cheek/jaw weights created an implausible hourglass/pinch.
  k=1.0 if d['costume']=='royal' else .48
  rows[:,1]*=1+k*(self.p['jaw']-1)*np.exp(-((rows[:,0]-.17)/.21)**2)+k*(self.p['cheek']-1)*np.exp(-((rows[:,0]-.42)/.17)**2)
  rows[:,1]*=1+(self.p['chin']-.78)*np.exp(-((rows[:,0]-.04)/.10)**2)*(.7 if d['costume']=='royal' else .48)
  
  if d['stage']=='child':
   rows[:,1]*=1+.052*ga(rows[:,0],.24,.18)+.044*ga(rows[:,0],.10,.12);rows[:,2]*=1+.035*ga(rows[:,0],.28,.20)
  elif d['stage']=='mature':
   rows[:,1]*=1-.023*ga(rows[:,0],.42,.15);rows[:,2]*=1-.045*ga(rows[:,0],.55,.14)
  self.section=PchipInterpolator(rows[:,0],rows[:,1:],axis=0)
 def widths(self,y):return self.section(np.clip(y,0,1))*np.array([self.w,self.dep,self.dep])
 def front(self,x,y):
  y=np.asarray(y);x=np.asarray(x);r,f,b=np.moveaxis(self.widths(y),-1,0);a=abs(x)
  dome=f*np.clip(1-(x/r.clip(.0001))**2,0,1)**(.44+.08*sm(.65,.94,y))
  # cheekbones, chin, lips philtrum, brow, actual nasal projection in metres
  dome+=.009*self.p['cheek']*ga(a,.044,.023)*ga(y,.40,.105)
  dome+=.003*self.p['chin']*ga(a,0,.031)*ga(y,.12,.08)
  dome-=.004*ga(a,.038,.020)*ga(y,.55,.07)
  dome+=.003*ga(a,.040,.024)*ga(y,.65,.08)
  dome+=self.p['nose']*((.015 if self.d['costume']=='royal' else .013)*ga(a,0,(.011 if self.d['costume']=='royal' else .010)*self.p['nosew'])*ga(y,.51,.115)+.017*ga(a,0,.010*self.p['nosew'])*ga(y,.365,.052)+.006*ga(a,.012*self.p['nosew'],.006)*ga(y,.34,.035))
  dome+=.003*ga(a,0,.026)*ga(y,.25,.05)
  return dome
 def zmap(self,y):
  stages={'child':.044,'teen':.037,'young':.033,'adult':.028,'mature':.023}
  k=.043 if self.d['costume']=='royal' else stages[self.d['stage']]
  return y-k*ga(y,.51,.26)*sm(0,.055,y)*sm(1,.94,y)
 def point(self,x,y,extra=0):
  return v(x,self.cy-self.front(x,y)-extra,self.z0+self.zmap(y)*self.h)
 def surface(self,a,y,extra=0):
  r,f,b=np.moveaxis(self.widths(y),-1,0);x=r*sin(a);fr=cos(a)
  yy=np.where(fr>=0,self.cy-self.front(x,y),self.cy-b*fr)
  return v(x+extra*sin(a),yy-extra*fr,self.z0+self.zmap(y)*self.h)
 def fullhead(self,M,basep,basef,bids,angles,ctr):
  p=list(basep);f=list(basef);N=128
  # 3 independent neck->jaw transition rings follow real cut boundary then
  # conform to independent cranial meridians. The seam is shared by index.
  ring0=basep[bids];prev=list(bids)
  for t in [.16,.34,.56,.78,1.]:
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
  p=np.asarray(p)
  # Preserve the authentic rounded jaw and exact shared neck topology. A
  # previous wide lower-head blend made the neck look constricted. Instead
  # smooth only the small actual transition band, following real connected
  # topology and limiting total displacement to 2.5mm. No global facial
  # resculpt, hidden polygons or image-domain concealment.
  before=p.copy();cutz=float(ring0[:,2].mean());adj=[set() for _ in p]
  for fa in f:
   for a,b in zip(fa,fa[1:]+fa[:1]):adj[a].add(b);adj[b].add(a)
  band=np.where((p[:,2]>cutz-.022)&(p[:,2]<self.z0+.027)&(abs(p[:,0])<self.w*.84))[0]
  for _ in range(7):
   dst=p.copy()
   for k in band:
    if not adj[k]:continue
    z=p[k,2];wgt=.42*float(ga(z,cutz+.006,.016))
    n=np.array(list(adj[k]),int);dq=p[n].mean(0)-p[k];dq[2]*=.28
    dst[k]+=dq*wgt
   v0=dst-before;ln=np.linalg.norm(v0,axis=1);scale=np.minimum(1.,.0025/np.maximum(ln,1.e-12))
   p=before+v0*scale[:,None]
  col=face_color(self.d,p)
  idx=np.arange(len(p))>=startface
  yn=np.clip((p[idx,2]-self.z0)/self.h,0,1)
  front=sm(self.cy+.01,self.cy-.03,p[idx,1])
  c=face_color(self.d,p[idx],yn,p[idx,0])
  # Preserve a continuous body-to-face skin palette. Earlier source jumped
  # from the darker anatomical body tint to the front facial palette at the
  # exact neck-bridge index boundary, producing an artificial pale band.
  # Blend pigmentation naturally across the actor's lower jaw instead.
  skin_blend=front*sm(.015,.19,yn)
  col[idx]=mix(col[idx],c,skin_blend[:,None])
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
   mid=.532+(.045 if d['costume']=='royal' else .040 if d['costume']=='athlete' else .024)*(t-.5)+sl
   up=mid+(.047 if d['stage']=='child' else .033 if d['costume']=='royal' else .032)*p['eye']*s**.79
   lo=mid-(.032 if d['stage']=='child' else .020)*p['eye']*s**.83
   b=lin(31)[:,None];yy=lo*(1-b)+up*b
   dep=.0006+.0017*s+.0024*sin(pi*b)*s
   q=self.point(x,yy,dep)
   irx=inner+ew*.56;iry=.532
   rr=np.hypot(abs(x)-irx,(yy-iry)*h)
   iris_r=ew*(.27 if d['costume']=='royal' else .26 if d['stage']=='child' else .25)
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
   bx=side*(inner-.002+(ew+.004)*t);by=up+.045+.010*sin(pi*t)+p['brow']*.085*(t-.5)
   by+=(.011 if d['costume']=='royal' else .003)*t
   if d['costume']=='royal':by=.600+.040*t+.016*s**.85
   if d['costume']=='athlete':by=.594+.026*t+.013*s
   wide=(.0065+.011*sin(pi*t)**.84)*s**.42 if d['costume']=='royal' else (.0055+.0072*sin(pi*t)**.84)*s**.42
   self.patch(M,bx,by+wide,by-wide,d['hair'],.0019,9,1)
  M.section('Face • sculpt details mouth and nose')
  t=lin(78);a=t*2-1;s=sin(pi*t).clip(0,1)
  # nasal alae rails, subtle highlights and nostrils on actual curved skin
  for side in [-1,1]:
   x=side*(.0065+.0092*p['nosew']*t);yy=.334+.008*s-.001*t
   self.rail(M,x,yy,.0009*s**.7,'5d332b',.00085,3)
   self.rail(M,side*(.0126+.0022*p['nosew']*s),.363-.029*t,.00055*s,'9e5540',.00072)
  self.rail(M,-.003+.006*t,.371+.003*s,.00065*s,'f3b584',.00095,3)
  # young mouth subtle asymmetric smile or stern line from individual design
  x=a*w*.33*p['mouth'];mid=.220+.005*a*a+(p['brow']+.02)*.040*a*a
  
  if d['costume']=='follower':mid+=.020*a*a+.009*a
  if d['costume']=='boy':mid+=.028*a*a+.014*a
  if d['costume']=='child_frock':mid+=.011*a*a
  # Distinct worn and alert expressions instead of identical straight lips.
  if d['costume']=='traveller':mid-=.024*a*a+.008*a
  if d['costume']=='messenger':mid+=.010*a*a+.006*a
  upper=mid+.014*p['lip']*s*(.75+.32*ga(abs(a),.25,.22));lower=mid-.021*p['lip']*s
  lipbase=grad('884b3b','b66e50',s*.43)
  self.patch(M,x,upper,mid,lipbase,lambda b:.0008+.0013*sin(pi*b)*s,9)
  self.patch(M,x,mid,lower,grad('ab5d46','d08762',s*.42),lambda b:.0007+.0014*sin(pi*b)*s,9)
  self.rail(M,x,mid-.0006,.00045*s,'63332c',.0021+.0007*s,3)
  self.rail(M,x*.42,.209+.002*s,.0005*s,'e59a69',.0025)
  if d['stage']=='mature':
   for side in [-1,1]:
    x=side*(.020+.014*t);yy=.36-.15*t
    self.rail(M,x,yy,.00052*s,'85503d',.0007)
    self.rail(M,side*(.024+.025*t),.494-.014*s,.00048*s,'8e5448',.0008)
    self.rail(M,side*(.048+.012*t),.526-.013*t,.00042*s,'84503b',.0006)
    self.rail(M,side*(.009+.028*t),.710+.005*s,.00037*s,'925e43',.0005)
  if d['hair_style'] in ['farmer','roadwrap']:
   for side in [-1,1]:
    x=side*(.002+(.031 if d['hair_style']=='farmer' else .024)*t);mid=.257+.006*s-.024*t
    self.patch(M,x,mid+(.025 if d['hair_style']=='farmer' else .008)*s,mid-(.010 if d['hair_style']=='farmer' else .006)*s,d['hair'] if d['hair_style']=='farmer'else '6f4736',.0022,12)
    if d['hair_style']=='farmer':
     self.rail(M,x,mid+.009*s,.0008*s,'6b5141',.0033)

  # sculpted pinnae side/back, no floating ornaments
  for side in [-1,1]:
   M.section('Face • ear '+str(side))
   center=np.array([side*self.w*.96,self.cy+.014,self.z0+self.h*.49])
   M.ball(center,[.010*(self.w/.08),.014,.027*self.h/.23],self.d['skin'],1,n=24,m=17)
   a=lin(32);angle=2*pi*a
   path=center+v(side*(.005+.004*cos(angle)),.009*sin(angle),.021*cos(angle)*self.h/.23)
   M.tube(path,.0017,'9a563d',1,7,normal=(1,0,0),loop=True)
   M.ball(center+[side*.007,-.008,-.002],[.0025,.0047,.007],'9c5541',1,n=18,m=13)
 def hair(self,M):
  d=self.d;style=d['hair_style'];hair=d['hair'];stretch=1.0
  M.section('Hair • sculpted scalp and layered locks')
  a=wheel(128);fr=cos(a)
  # Hairline forms asymmetric front fringe and natural nape. No bulb spheres.
  base=.55+.21*sm(-.15,.95,fr)
  if style=='quiff':base+=.070*ga(a,.46,.58)-.070*ga(a,5.94,.4)
  elif style=='prince':base+=.025*sin(2*a)-.090*ga(a,.68,.54)-.035*ga(a,5.8,.55)
  elif style=='fringe':base-=.085*ga(a,.22,.50)+.065*ga(a,6.0,.49)
  elif style=='tuft':base-=.060*ga(a,.30,.37)+.07*ga(a,5.85,.32)
  elif style=='crop':base+=.040
  elif style=='pigtails':base+=.025*cos(2*a)
  t=lin(55)[:,None];yy=base*(1-t)+.997*t
  thickness=.0030+.0092*sin(pi*t)**.7
  if style in ['crop','neat','farmer']:thickness*=.65
  p=self.surface(a,yy,thickness);p[:,:,2]+=(.025 if style=='prince' else .025 if style=='quiff' else .015 if style=='tuft' else .009)*t**1.65
  if style=='prince':
   p[:,:,2]+=.007*sin(2*a+.6)*sin(pi*t)**1.15
   p[:,:,0]+=.005*sin(a*7+3*t)*sin(pi*t)**1.3
  hairwaves=.13*ga(sin(a*12+5*t),.90,.53)*sin(pi*t)**.47
  c=grad(hair,'604b42',hairwaves+.09*sin(a)[None,:]**2)
  M.patch(p,c,1)
  # Broad sculpted swept locks as lens-shaped surface strips following cap.
  locks={
   'prince':[(-.44,.925,.85,.665,.32),(-.32,.975,1.28,.70,.34),(-.10,.975,1.74,.65,.27),(-.35,.92,-1.08,.68,.24),(-.16,.965,-1.50,.67,.27),(1.1,.93,2.45,.61,.28),(-1.0,.94,-2.61,.59,.24),(.8,.96,2.9,.56,.19),(1.8,.94,3.14,.53,.20),(-.8,.96,-2.95,.55,.20),(-1.8,.94,-3.14,.53,.20),(.1,.985,2.0,.76,.21)],
   'quiff':[(.15,.88,1.30,.66,.27),(.05,.94,-1.20,.69,.22),(.15,.95,1.73,.65,.25),(-.80,.91,-2.45,.56,.22),(.9,.90,2.47,.57,.25)],
   'fringe':[(-.30,.93,-.24,.65,.20),(.0,.955,.42,.65,.21),(.25,.93,.91,.68,.23),(-.62,.93,-1.55,.64,.26),(.55,.94,1.85,.59,.23)],
   'tuft':[(.0,.91,-.60,.64,.24),(-.1,.96,-1.1,.69,.20),(.07,.96,.48,.65,.20),(.28,.96,1.25,.63,.23),(-.5,.91,-1.45,.64,.19)],
  }.get(style,[(-.2,.94,-1.4,.72,.22),(.2,.94,1.4,.70,.22),(.4,.97,2.4,.63,.22),(-.4,.97,-2.4,.63,.22)])
  for i,(a0,y0,a1,y1,wd) in enumerate(locks):
   t=lin(38)[:,None];u=lin(13)[None,:]*2-1
   aa=a0+(a1-a0)*sm(0,1,t)+wd*u*(sin(pi*t)**.5+.025)
   yy=y0+(y1-y0)*t +.028*abs(u)*sin(pi*t)
   aa=aa+ .075*sin(pi*t)*u
   rad=.004+(.015 if style=='prince' else .012)*sin(pi*t)**.60*np.sqrt(np.clip(1-u*u,0,1))
   if style in ['crop','neat','farmer']:rad*=.69
   q=self.surface(aa,yy,rad);q[:,:,2]+=(.013 if style=='prince' else .006)*sin(pi*t)**.9
   c=grad(hair,'715044',.22*ga(u,-.3,.25)*sin(pi*t)**.8+.08*ga(u,.55,.25)*sin(pi*t)**.9)
   M.patch(q,c,1,False)
  if style=='prince':
   # Fine comb lines follow cap surface rather than sit on it as loose rods.
   # Different part direction and curvature by role.
   Nlines=13 if style in ['prince','neat','farmer'] else 9
   for k in range(Nlines):
    t=lin(40);theta0=-.50+k*.057;theta1=.63+k*.13
    yy=.965-(.25+.02*sin(k*1.6))*t
    aa=theta0+(theta1-theta0)*sm(0,1,t)+.035*sin(pi*t+k*.4)
    pp=self.surface(aa,yy,.010+.010*sin(pi*t)**.6)
    pp[:,2]+=.009*sin(pi*t)
    c=grad(hair,'6d5144',.12+.12*sin(pi*t)**.8)
    M.tube(pp,np.maximum(.00025,.00062*sin(pi*t)**.55),c,1,6)
  if style in ['prince','quiff','fringe','tuft','neat','farmer']:
   # Independent groom locks: taper to explicit points, curl nape and fringe in
   # native geometry, instead of repeating the same helmet hair cap on every role.
   # Coordinates are sculpted per style: start theta/heights, end theta/heights, width
   groom={
    'prince':[(-.63,.935,.37,.660,.30),(-.40,.956,.79,.685,.31),(-.14,.975,1.14,.638,.30),(-.47,.933,-.95,.625,.25),(1.14,.810,1.53,.622,.15),(-1.19,.800,-1.54,.608,.15),(-1.85,.890,-2.63,.525,.19),(1.87,.892,2.66,.538,.18)],
    'quiff':[(.30,.965,-.38,.58,.26),(.50,.946,-.70,.67,.28),(.69,.91,-1.22,.67,.25),(-.24,.955,.85,.66,.22)],
    'fringe':[(-.47,.895,-.68,.61,.15),(-.29,.925,-.37,.61,.16),(-.08,.943,-.05,.62,.18),(.12,.946,.34,.622,.20),(.36,.93,.73,.65,.21)],
    'tuft':[(-.5,.95,-.73,.63,.20),(-.25,.96,-.21,.58,.17),(.06,.975,.29,.57,.17),(.24,.96,.68,.61,.19)],
    'neat':[(-.20,.91,-1.0,.69,.17),(.11,.92,1.46,.70,.17),(-1.64,.76,-2.6,.545,.18),(1.62,.74,2.61,.54,.19)],
    'farmer':[(-.39,.93,.61,.70,.22),(-.15,.958,1.05,.67,.24),(.18,.945,1.44,.69,.17),(-1.39,.81,-2.10,.57,.12)],
   }[style]
   for idx,(a0,y0,a1,y1,wd) in enumerate(groom):
    t=lin(40)[:,None];u=lin(17)[None,:]*2-1
    aa=a0+(a1-a0)*sm(0,1,t)+wd*u*(.3+.7*sin(pi*t)**.6)*(1-t)**.9
    yy=y0+(y1-y0)*t+.025*abs(u)*sin(pi*t)
    tip=.004+.010*sm(.45,1,t)
    if style in ['quiff','tuft']:tip+=(.008 if style=='tuft' else .012)*sin(pi*t)**.8
    depth=tip+(.017 if style=='prince' else .012)*sin(pi*t)**.7*np.sqrt(np.clip(1-u*u,.0,1))
    q=self.surface(aa,yy,depth)
    q[:,:,2]+=(.022 if style=='quiff' else .018 if style=='tuft' else .013)*sin(pi*t)**1.2
    col=grad(hair,'76604b',.27*ga(u,-.27,.24)*sin(pi*t)**.7+.09*ga(u,.57,.28)*sin(pi*t))
    M.patch(q,col,1,False)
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
   a=wheel(120);t=lin(45)[:,None];cloth=self.d['palette'][1]
   if style=='roadwrap':
    # Broad practical asymmetrically wound headcloth. The rear fabric hangs
    # from the same continuous surface, no disconnected cloth tail.
    base=.57+.17*sm(-.10,.92,cos(a))-.20*ga(a,3.65,.50)
    rad=.014+.010*sin(pi*t)**.8
   else:
    # Distinct open-faced envoy hood, shaped over the nape and sides; retain
    # uncovered eyebrow, nose, cheeks and lips instead of another skullcap.
    base=.43+.32*sm(-.28,.97,cos(a))+.025*sin(2*a)
    rad=.013+.007*sin(pi*t)**.8+.003*(.5+.5*cos(7*a+1.7*t))*sin(pi*t)
   yy=base*(1-t)+.995*t
   q=self.surface(a,yy,rad)
   if style=='hood':q[:,:,2]+=.005*sin(pi*t)*(.4+.6*(1-cos(a))*.5)
   c=grad(cloth,'b4a58c',.09*sin(pi*t)**.7+.08*ga(sin(a*5),.8,.6))
   M.patch(q,c,1)
   # Actual lower wrap folds trace the material's exact curved surface.
   # A visible woven edging follows every row, avoiding loose disconnected
   # lines and breaking the previous uniform helmet-like silhouette.
   for j in [0,4,8]:
    curve=q[j].copy();curve[:,0]+=.0012*sin(a);curve[:,1]-=.0012*cos(a)
    M.tube(curve,.0019,grad(cloth,'c8a67d',.33 if j==0 else .22),1,8,loop=True,normal=(0,0,1))
def patch_from_body(M,p,faces,n,field,name,col,offset=.008,fold=.004,mode=1,custom=None,fit=None):
 # Clip actual native polygons at continuous field rather than jagged face selection.
 pts=[];norm=[];fs=[];idx={}
 values=np.array([field(v)for v in p],float)
 def add(v,normal):
  key=tuple(np.round(v,7))
  if key not in idx:idx[key]=len(pts);pts.append(v.copy());norm.append(normal.copy())
  return idx[key]
 for f in faces:
  if not any(values[i]>=0 for i in f):continue
  out=[]
  for k,i in enumerate(f):
   j=f[(k+1)%len(f)];va,vb=values[i],values[j];a,b=p[i],p[j];inside=va>=0;ib=vb>=0
   if inside:out.append(add(a,n[i]))
   if inside!=ib:
    t=va/(va-vb);q=a+(b-a)*t;no=n[i]+(n[j]-n[i])*t;out.append(add(q,no))
  out=list(dict.fromkeys(out))
  if len(out)>2:fs.append(out)
 if not fs:raise RuntimeError('empty garment '+name)
 q=np.asarray(pts);nn=unit(np.asarray(norm))
 if name=='Wardrobe • physically separated leg fabric' and mode==1 and fold<.013:
  z=q[:,2];scale=max(float(z.max()),.5);a=np.arctan2(q[:,1],abs(q[:,0])-.095*scale/.95)
  narrow=(.5+.5*cos(5*a+1.1*sin(9*z)+.7*cos(16*z)))**2
  local=(.5+.5*sin(29*z+2.8*sin(a)+1.4*cos(2*a)))**2
  gather=.30+.70*ga(z,.49*scale,.13*scale)
  factor=offset+fold*(.72*narrow+.28*local*gather)
 else:
  factor=offset+fold*(.5+.5*sin(q[:,2]*44+q[:,1]*18+3*sin(q[:,0]*15)))**2
 pp=q+nn*factor[:,None]
 if custom is not None:pp=custom(q,nn,pp)
 if fit is not None:pp=q+(pp-q)*fit(q)[:,None]
 if name in ('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves'):
  M.cloth_anchors[name]={'points':q.tolist(),'normals':nn.tolist()}
 cc=grad(col,'c8ab77',.04+.04*sin(q[:,2]*6)**2)
 M.section(name);M.addpoly(pp,fs,cc,mode)
 # add contiguous native boundary reinforcement from actual clipped mesh.
 edge=Counter(tuple(sorted((f[k],f[(k+1)%len(f)])))for f in fs for k in range(len(f)))
 bd=[e for e,v in edge.items()if v==1]
 return pp,bd,fs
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
def ring_surface(M,p,zs,colour,pad=.04,fold=.012,name='Cloth',hem=False,radius_extra=0,xlim=None,style=None):
 a=wheel(96)[None,:];t=lin(len(zs))[:,None];rows=np.array([radii(p,z,.030,xlim=xlim,pad=pad)for z in zs])
 
 for _ in range(8):rows[1:-1]=(rows[:-2]+2*rows[1:-1]+rows[2:])/4
 rx,ry,cy=np.moveaxis(rows[:,None,:],-1,0)
 # pleats and gravity folds grow toward hem, no negative offsets into skin
 foldamp=fold*(.35+.65*(1-t));r=radius_extra+foldamp*(.5+.5*cos(a*11+1.1*t+sin(a*3)))**1.8
 hemshape=.0025*sin(a*7)
 if style=='traveller':
  # Weathered traveling wrap coat: continuous uneven fabric hem with front
  # knee clearance and modest longer rear fall, retained physical seams.
  hemshape=.032*cos(a)+.021*sin(a)+.012*cos(2*a)+.0025*sin(a*7)
 elif style=='messenger':
  # Mobile envoy's shorter diagonal wrap skirt, asymmetric point rather than
  # the same rectangular tunic worn by other roles.
  hemshape=-.030*cos(a)+.025*sin(a)+.014*cos(2*a)+.0025*sin(a*7)
 elif style=='follower':hemshape=.010*cos(a)+.013*sin(a)+.003*cos(3*a)
 elif style=='boy':hemshape=.014*sin(2*a)+.004*sin(a*7)
 elif style=='attendant':hemshape=.020*cos(a)+.005*cos(2*a)
 elif style=='farmer':hemshape=.012*sin(a)+.004*cos(3*a)
 elif style=='child_frock':hemshape=.008*cos(5*a)+.004*sin(3*a)

 q=v((rx+r)*sin(a),(ry+r)*-cos(a)+cy,np.asarray(zs)[:,None]+hemshape*((1-t)**3))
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
def surface_ray(points,faces,queries,axis=1,toward=-1):
 pts=np.asarray(points);tris=pts[tri_faces(faces)]
 dims=[k for k in range(3)if k!=axis];a=tris[:,0,dims];b=tris[:,1,dims];c=tris[:,2,dims]
 ab=b-a;ac=c-a;det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
 mn=np.min(tris[:,:,dims],axis=1);mx=np.max(tris[:,:,dims],axis=1)
 Q=np.asarray(queries);orig=Q.shape[:-1];out=np.empty(orig+(3,),float)
 tree=cKDTree(pts[:,dims])
 for idx,x in np.ndenumerate(Q[...,0]):
  query=Q[idx];valid=(abs(det)>1.e-13)&(mn[:,0]<=query[0]+1.e-9)&(mx[:,0]>=query[0]-1.e-9)&(mn[:,1]<=query[1]+1.e-9)&(mx[:,1]>=query[1]-1.e-9)
  ids=np.where(valid)[0];qa=query-a[ids];u=(qa[:,0]*ac[ids,1]-qa[:,1]*ac[ids,0])/det[ids];v=(ab[ids,0]*qa[:,1]-ab[ids,1]*qa[:,0])/det[ids]
  ok=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1+1.e-7)
  if ok.any():
   ids=ids[ok];u=u[ok];v=v[ok];depth=tris[ids,0,axis]+u*(tris[ids,1,axis]-tris[ids,0,axis])+v*(tris[ids,2,axis]-tris[ids,0,axis])
   out[idx][dims]=query;out[idx][axis]=depth.min()if toward<0 else depth.max()
  else:
   # outside visible surface: snap to actual nearest fabric boundary rather than
   # leaving the cloth vertex floating where no ray hit exists.
   _,i=tree.query(query);out[idx]=pts[int(i)]
 return out
def body_garments(M,d,p,faces,j,arm):
 N=normals(p,faces);core=p[arm<.15];corefaces=[f for f in faces if max(arm[np.asarray(f)])<.17]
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
 # The lower textile must actually end inside the waist binding. Previous
 # cut at waist+2.5% of height left an extra strip of trousers ABOVE the
 # visible belt; exact pixel raycast identified shirt crossing that strip.
 # Tuck the garment edge beneath the real belt and outer coat rather than
 # hide the bleed by changing camera or recoloring the rendered artifact.
 pant_top=waist-.006
 def leg_mask(c):
  x,y,z=c;lim=(.128 if z>H*.39 else .20)*H
  return min(z-pant_lo,pant_top-z,lim-abs(x))
 delta={'royal':.015,'messenger':.019,'traveller':.021,'student':.016,'follower':.018,'athlete':.016,'boy':.016,'child_frock':.014,'farmer':.018,'attendant':.016}[sty]
 def dhoti_shaping(q,nn,pp):
  # Same connected source leg cloth shell: sculpt gathered dhoti pleats into
  # its own coordinates, not an added apron or disconnected pasted panel.
  t=np.clip((hip+.025-q[:,2])/(hip+.025-pant_lo),0,1)
  amp=np.sin(pi*t)**.70
  xx=q[:,0];yy=q[:,1]
  extra=.014*amp*(.35+.65*(.5+.5*cos(xx*65+2.1*t))**1.7)
  out=pp+nn*extra[:,None]
  front=sm(0,-.080,yy);back=sm(0,.080,yy)
  pleat=.010*amp*ga(abs(xx),.075,.09)*(.5+.5*cos(xx*74+2*t))**1.35
  out[:,1]-=front*pleat;out[:,1]+=back*pleat*.52
  return out
 # Anatomically compressed cloth allowance near the mutually facing crotch.
 # Preserve larger actual outer cloth folds while removing fold-through risk.
 def leg_fit(q):
  return 1-.93*ga(abs(q[:,0]),0,.030*H)*ga(q[:,2],hip-.057*H,.072*H)
 leg_pp,leg_bd,leg_sel=patch_from_body(M,p,corefaces,N,leg_mask,'Wardrobe • physically separated leg fabric',pants,delta,{'royal':.014,'messenger':.0095,'traveller':.0115,'student':.0080,'follower':.0090,'athlete':.0095,'boy':.0090,'child_frock':.0065,'farmer':.0105,'attendant':.0080}[sty],custom=dhoti_shaping if sty=='farmer' else None,fit=leg_fit)
 # Torso cloth sleeve line follows body A-pose actual surfaces, tangent-based
 # shoulder opening and neckline cut. Garment top individually varied in length.
 sleeve={'royal':.115,'follower':.13,'student':.12,'athlete':.085,'boy':.12,'child_frock':.13,'traveller':.18,'farmer':.10,'attendant':.13,'messenger':.145}[sty]*H
 sleeve_cut=shoulder-sleeve
 if sty=='athlete':sleeve_cut=shoulder-.055*H
 upperlo=waist-.037
 def topmask(c):
  x,y,z=c;ax=abs(x)
  maxneck=neck-.043*H+.040*H*sm(.023*H,.073*H,ax)
  low=upperlo+(sleeve_cut-upperlo)*sm(sw*.82,sw*1.12,ax)
  return min(z-low,maxneck-z)
 # Fit only the inner axilla crease to a compressed cloth allowance; outer
 # shoulders, body and sleeve retain their intended stylized fabric volume.
 def shirt_fit(q):
  return 1-.91*ga(abs(q[:,0]),sw*.91,.039*H)*ga(q[:,2],shoulder-.105*H,.061*H)
 def woven_child_front(q,nn,pp):
  x,y,z=q.T
  # Broad woven fabric allowance; no fine sinusoidal creases on front.
  w=sm(.775,.808,z)*sm(.933,.905,z)*sm(.091,.068,abs(x))*sm(-.025,-.052,y)
  base=q+nn*.013
  out=pp*(1-w[:,None])+base*w[:,None]
  return out
 pp,bd,sel=patch_from_body(M,p,faces,N,topmask,'Wardrobe • smoothly tailored collar and sleeves',pal[0],.0095,.0042 if sty not in ['royal','traveller','messenger'] else .007,custom=woven_child_front if sty=='child_frock' else None,fit=shirt_fit)
 # gravity-driven tunic skirt over hip, flared hem actual continuous ring
 hem=hip-.115*H
 if sty=='royal':hem=hip-.14*H
 if sty=='child_frock':hem=knee+.035*H
 if sty=='farmer':hem=hip-.025*H
 if sty=='athlete':hem=hip+.005*H
 if sty=='boy':hem=hip-.07*H
 if sty=='traveller':hem=hip-.23*H
 if sty=='messenger':hem=hip-.100*H
 if sty=='student':hem=hip-.105*H
 if sty=='attendant':hem=hip-.175*H
 zs=np.linspace(hem,waist-.004 if sty!='royal' else waist+.010,27)
 # ring shell derived from physical limb and hip hull; torso top connected at belt covered seam
 skirtcore=np.vstack([core,leg_pp]);q=ring_surface(M,skirtcore,zs,pal[0],pad=.012 if sty!='child_frock' else .020,fold=.013 if sty=='royal' else .014 if sty=='child_frock' else .0095 if sty in ['student','attendant','boy','athlete'] else .0115,name='Wardrobe • flared continuous woven tunic',xlim=None,style=sty)
 skirtq=q.copy();border=pal[1] if sty=='royal' else pal[2]
 M.section('Wardrobe • hem woven border')
 loop_band(M,q[0],border,.0035 if H>1.4 else .003)
 loop_band(M,q[2],border,.0025)
 # Actual fitted belt, three soft concentric trim rows
 bbase=skirtq[-1].copy();ctr=bbase.mean(0);radial=unit(bbase-ctr);radial[:,2]=0.
 # Actual outer tunic ring boundary defines the fitted waist tie, not a second
 # independently sized rigid disk. Gentle thickness follows textile.
 bqs=[]
 if sty not in ('royal','child_frock'):
  # Taper the actual wrap belt over the shirt, and tuck lower outer coat
  # fabric beneath it; avoid the prior white/cloth rim sticking out above a
  # rigid circular belt. The belt's top ring follows actual shirt geometry.
  rx,ry,cy=radii(pp,waist+.012,.020,pad=.006)
  aa=wheel(len(bbase));belt_top=v(rx*sin(aa),-ry*cos(aa)+cy,np.full(len(bbase),waist+.015))
 else:belt_top=bbase.copy()
 for t in lin(9):
  # The lower wrap must remain outside the actual tucked tunic until its
  # top boundary at waist-4mm. Tapering from the belt's very first row
  # caused 210 actual belt↔tunic crossings and a visible green fabric spot
  # on the student waist. Begin the smooth taper only ABOVE this seam.
  blend=sm(.46,1,t) if sty!='royal' else t
  q=(1-blend)*bbase+blend*belt_top
  zrow=waist-.017+.032*t
  # On the envoy's asymmetric rear coat, the lower outer cloth ring is wider
  # than the top seam. Exact belt audit found 126 rear belt-to-coat pairs.
  # Follow the *actual* outer coat cross-section at each lower belt row,
  # rather than wrapping its entire depth around only the very top radius.
  if sty in ('messenger','follower','athlete','attendant','child_frock') and zrow<=waist-.004:
   q=np.array([[np.interp(zrow,skirtq[:,k,2],skirtq[:,k,axis])for axis in [0,1]]+[zrow] for k in range(len(bbase))])
   direction=unit(q-q.mean(0));direction[:,2]=0.
  else:direction=radial
  q=q+direction*(.0045+.0015*cos(2*pi*t));q[:,2]=zrow;bqs.append(q)
 q=np.asarray(bqs);M.section('Wardrobe • fitted cloth belt')
 beltpal='80503a' if sty=='royal' else ('9a4536' if sty=='attendant' else pal[1])
 M.patch(q,grad(beltpal,'ccb27f',.045+.04*sin(lin(9)[:,None]*pi)**2+0*q[:,:,0]),1)
 M.section('Wardrobe • belt woven edging');loop_band(M,q[0],border,.0022);loop_band(M,q[-1],border,.0022)
 # Waist textile knot with real two-tail drape on specific everyday characters.
 if sty in ['student','attendant','boy','athlete','farmer']:
  pos=q[4,16].copy();M.section('Wardrobe • tied waist sash')
  M.ball(pos+[.004,-.004,0],[.018,.012,.016],beltpal,1,n=22,m=15)
  for i in [-1,1]:
   t=lin(24)[:,None];u=lin(11)[None,:]-.5
   tq=v(pos[0]+i*.012*t+u*.024*(1-.18*t),pos[1]-.004-.012*t-.004*cos(pi*u*4),pos[2]-.080*t-.015*i*t)
   M.patch(tq,grad(beltpal,border,.05+.05*cos(4*pi*u+2*t)**2),1,False)
 # Neckline band. Front dips naturally, use extracted body sample envelope.
 def border_loops(points,edges,filterfun=None):
  graph=defaultdict(list)
  for i,j in edges:
   graph[i].append(j);graph[j].append(i)
  rem=set(tuple(sorted(e))for e in edges);loops=[]
  while rem:
   i,j=next(iter(rem));rem.remove(tuple(sorted((i,j))));chain=[i,j]
   while True:
    candidates=[a for a in graph[chain[-1]] if tuple(sorted((chain[-1],a)))in rem]
    if not candidates:break
    a=candidates[0];rem.remove(tuple(sorted((chain[-1],a))));chain.append(a)
    if a==i:break
   q=points[chain]
   if len(q)>5 and (filterfun is None or filterfun(q)):
    closed=chain[0]==chain[-1]
    if closed:q=q[:-1]
    # smooth boundary from real mesh edge data and keep offsets very small.
    for _ in range(2):
     if closed:q=(np.roll(q,1,axis=0)+2*q+np.roll(q,-1,axis=0))/4
     else:q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    if np.linalg.norm(np.diff(q,axis=0),axis=1).min()<1.e-6:continue
    loops.append((q,closed))
  return loops
 M.section('Wardrobe • actual-boundary woven collar and sleeve trim')
 for qq,closed in border_loops(pp,bd,lambda q:q[:,2].mean()>waist+.12):
  M.tube(qq,.0024,border,2,8,normal=(0,-1,0),loop=closed)
 if sty=='royal':
  # individually authored royal shoulder gold plates: real body-contact surfaces,
  # articulated shells over white tunic and sculpted breast trim. Not weapons.
  for side in [-1,1]:
   def mask(c):
    x,y,z=c;return min(side*x-sw*.65,z-(shoulder-.057*H),neck+.004-z,sw*1.30-side*x)
   try:
    # The fitted gold panel is traced from actual tailored cloth topology,
    # not a detached inflated body shell. Matte finish and thin raised edging.
    pn=normals(pp,sel)
    plate,pedges,pfaces=patch_from_body(M,pp,sel,pn,mask,'Royal • curved shoulder gold plate '+str(side),'bd9249',.0055,.0015,1)
    M.section('Royal • embossed shoulder edging '+str(side))
    for qq,closed in border_loops(plate,pedges):M.tube(qq,.0016,'d4ab58',1,8,normal=(0,-1,0),loop=closed)
   except RuntimeError:pass
  # elegant gold trim along torso panel, from shoulder around upper chest.
  M.section('Royal • embossed chest piping')
  for side in [-1,1]:
   t=lin(52);x=side*(sw*.80-(sw*.80-.032)*t);z=shoulder+.006-.21*t
   trace=surface_ray(pp,sel,np.column_stack([x,z]),axis=1,toward=-1);trace[:,1]-=.0025
   M.tube(trace,.0023,'d4a548',1,9)
  # lion seal on actual belt front, layered embossed organic relief
  M.section('Royal • lion seal clasp')
  y=surface_y(q.reshape(-1,3),.025,waist,True)-.010;C=np.array([.025,y,waist+.001])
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
  # Actual proximal index cross section. Intersect the connected skin surface
  # with a plane normal to the real bone, find closed boundary loops and select
  # nearest digit rather than neighboring fingers; fit band to that contour.
  f=j.get('joint-r-finger-2-1')
  if f is not None:
   g=j.get('joint-r-finger-2-2',f+np.array([0,0,-.035]));axis=unit(g-f);mid=f+.47*(g-f)
   signed=(p-mid)@axis;pts=[];ix={};ed=[]
   def pointkey(v):
    k=tuple(np.round(v,7))
    if k not in ix:ix[k]=len(pts);pts.append(v)
    return ix[k]
   for fa in faces:
    if min(signed[fa])>=0 or max(signed[fa])<=0:continue
    cuts=[]
    for i in range(len(fa)):
     a,b=fa[i],fa[(i+1)%len(fa)]
     if signed[a]*signed[b]>=0:continue
     t=signed[a]/(signed[a]-signed[b]);cuts.append(pointkey(p[a]+t*(p[b]-p[a])))
    if len(cuts)==2:ed.append(cuts)
   G=defaultdict(list)
   for a,b in ed:G[a].append(b);G[b].append(a)
   seen=set();loops=[]
   for i in G:
    if i in seen:continue
    todo=[i];found=[]
    while todo:
     k=todo.pop()
     if k in seen:continue
     seen.add(k);found.append(k);todo.extend(G[k])
    if len(found)>3:loops.append(np.asarray([pts[k]for k in found]))
   if loops:
    loop=min(loops,key=lambda q:np.linalg.norm(q.mean(0)-mid))
    center=loop.mean(0);u=unit(np.cross(axis,[0,1,0]));v0=unit(np.cross(axis,u))
    rel=loop-center;xx=rel@u;yy=rel@v0;th=np.mod(np.arctan2(yy,xx),2*pi);rr=np.hypot(xx,yy)
    order=np.argsort(th);th=th[order];rr=rr[order];angle=wheel(64)
    ring_radius=np.interp(angle,np.r_[th[-1]-2*pi,th,th[0]+2*pi],np.r_[rr[-1],rr,rr[0]])+.0021
    path=center+ring_radius[:,None]*(cos(angle)[:,None]*u+sin(angle)[:,None]*v0)
    M.section('Royal • right signet ring')
    M.tube(path,.00105,'d8ae57',2,10,normal=axis,loop=True,flatten=.89)
    front=path[np.argmin(path[:,1])];out=unit(front-center)
    M.ball(front+out*.0016,[.0033,.0019,.0038],'ae7933',2,n=20,m=12)
 if sty in ['follower','traveller','farmer','messenger']:
  # Continuous actual cloth from waist over shoulder to rear waist. Both faces
  # follow the corresponding clothed surface, and the shoulder folds connect.
  clothpoints=np.vstack([pp,skirtq.reshape(-1,3)])
  sgfs=strips(skirtq.shape[0],skirtq.shape[1]);clothfaces=list(sel)+[(f+len(pp)).tolist()for f in sgfs]
  sgn=-1 if sty in ['messenger','traveller','farmer']else 1
  w={'follower':.070,'traveller':.083,'farmer':.096,'messenger':.050}[sty]*H/1.7
  steps=42;t=lin(steps);x=sgn*(-sw*.52+(sw*.75+sw*.52)*t);zz=waist-.006+(shoulder-waist-.008)*t
  pc=np.stack([x,zz],axis=1);dv=unit(np.gradient(pc,axis=0));cross2=np.stack([-dv[:,1],dv[:,0]],axis=1)
  u=lin(18)[None,:]-.5; xx=x[:,None]+u*w*cross2[:,0,None];zs=zz[:,None]+u*w*cross2[:,1,None]
  queries=np.stack([xx,zs],axis=-1)
  qfront=surface_ray(clothpoints,clothfaces,queries,axis=1,toward=-1)
  qback=surface_ray(clothpoints,clothfaces,queries,axis=1,toward=1)
  fold=.0015+.002*cos(6*pi*u)*(sin(pi*t[:,None])**.8)
  qfront[:,:,1]-=.005+fold;qback[:,:,1]+=.005+fold
  if sty=='farmer':
   # Actual native BVH detected eight rear shoulder cloth chord crossings at
   # x=-.18,y=.058,z=1.31m despite positive vertex clearances. Local natural
   # fabric shoulder allowance follows that measured rear surface.
   qback[:,:,1]+=.012*ga(qback[:,:,0],-.181,.033)*ga(qback[:,:,2],1.307,.048)
  bridge=[]
  for t in lin(14)[1:-1]:
   qq=(1-t)*qfront[-1]+t*qback[-1]
   qtop=surface_ray(clothpoints,clothfaces,qq[:,[0,1]],axis=2,toward=1)
   # ensure transition at outer shoulder has genuine vertical garment clearance.
   qq[:,2]=np.maximum(qq[:,2],qtop[:,2]+.004)
   bridge.append(qq)
  q=np.concatenate([qfront,np.array(bridge),qback[::-1]],axis=0)
  c=grad(pal[2],pal[1],.08+.08*cos(6*pi*u+lin(len(q))[:,None]*2)**2);M.section('Wardrobe • continuous shoulder and rear fabric');M.patch(q,c,1,False)
  for k in [0,-1]:M.tube(q[:,k],.0018,pal[1],1,7)
  if sty=='messenger':
   C=qfront[2].mean(0)+[sgn*-.015,-.023,-.038];M.section('Envoy • travel satchel')
   M.ball(C,[.053,.020,.048],pal[1],1,n=34,m=22);M.ball(C+[0,-.014,.015],[.046,.014,.026],pal[0],1,n=32,m=18)
   M.ball(C+[0,-.028,-.002],[.009,.004,.009],pal[2],1,n=18,m=10)
   # Sealed rolled manuscript in a dedicated diagonal cloth cradle at the
   # outer belt. It is a true cylinder with wound ends and binding rings.
   M.section('Envoy • rolled academy scroll in waist cradle')
   axis=unit(np.array([sgn*.72,0,.69]));center=C+np.array([sgn*.055,-.022,-.005])
   pp0=center+lin(28)[:,None]*.148*axis-.074*axis
   M.tube(pp0,.014,pal[2],1,20,normal=(0,-1,0))
   for end in [-.069,.069]:
    ring(M,center+end*axis,axis,.012,.0028,'725333',1,n=32,k=8)
    M.ball(center+end*axis,[.010,.010,.010],'be9e63',1,n=20,m=13)
   for off in [-.034,.034]:ring(M,center+off*axis,axis,.0155,.0030,pal[1],1,n=28,k=8)
  if sty=='traveller':
   M.section('Wardrobe • tied road cloth bundle')
   C=qback[6].mean(0)+np.array([sgn*.035,.038,-.027])
   M.ball(C,[.074,.032,.055],pal[1],1,n=36,m=24)
   M.ball(C+[.006,.010,.048],[.025,.018,.017],pal[2],1,n=28,m=19)
   M.tube(np.array([C+[sgn*-.054,.037,-.004],C+[0,.040,.038],C+[sgn*.052,.035,-.007]]),.0048,pal[2],1,10,normal=(0,0,1))
  if sty=='follower':
   M.section('Wardrobe • woven shoulder tie knot')
   C=qfront[-4].mean(0)+np.array([.006,-.004,-.008])
   M.ball(C,[.022,.009,.016],pal[2],1,n=30,m=18)
   t=lin(25)[:,None];u=lin(12)[None,:]*2-1
   x=C[0]+.027*t+.016*u*(1-.65*t)
   y=C[1]-.007*sin(pi*t)+.002*cos(pi*u)+0*x
   z=C[2]-.044*t+.003*cos(pi*u)+0*x
   M.patch(v(x,y,z),grad(pal[2],pal[1],.13+0*x),1,False)

 if sty=='athlete':
  # registration tag, athletic headband and real wrist cloth bound to digit-free forearm
  M.section('Athlete • registration tag and arm wraps')
  C=np.array([.052,surface_y(pp,.052,shoulder-.10,True)-.008,shoulder-.10])
  # Actual native tag: small rounded fabric badge pinned to torso
  M.ball(C,[.014,.004,.023],pal[2],1,n=21,m=14)
  M.ball(C+[0,-.004,0],[.009,.002,.015],pal[1],1,n=20,m=12)
  for side in ['l','r']:
   wr=j['joint-'+side+'-hand'];el=j['joint-'+side+'-elbow'];axis=unit(el-wr);base=wr+.08*(el-wr)
   rr=.016*H/1.7
   for t in [-.005,.004,.013]:ring(M,base+t*axis,axis,rr,.0025,pal[2],1,n=30,k=8)
 if sty=='child_frock':
  # small discrete embroidered flower-shaped stitches on dress, no exposed body.
  M.section('Wardrobe • hand-sewn flower decorations')
  for x,z in [(0,waist-.12),(-.045,waist-.16),(.047,waist-.19),(-.020,waist-.25),(.055,waist-.28)]:
   C=np.array([x,surface_y(skirtq.reshape(-1,3),x,z,True)-.0028,z]);rx=.006
   for a in wheel(5):M.ball(C+[rx*sin(a),0,rx*cos(a)],[.0032,.0016,.0032],'e3bf77',1,n=12,m=8)
   M.ball(C,[.0031,.0018,.0031],pal[2],1,n=12,m=8)
 return {'waist':waist,'hem':hem,'ankle':ankle,'shoulder':shoulder}
def build_character(role):
 d=D[role];M=NativeMesh();P,F,j,morphs,arm=read_body(d)
 # Anatomical neck plane from actual CC0 joints. Move cut above joint neck but
 # below lowest jaw surface; custom head above is connected to the actual cut ring.
 cut=j['joint-neck'][2]+d['height']*.005
 p,f,bids,a,ctr,p_arm=clip_body(P,F,cut,arm)
 # Keep desired crown height with true anatomical face length; independently authored
 # head length starts just above neck. If source body is short-headed, extend only skull.
 crown=d['height'];faceh=d['height']/d['heads']
 z0=max(cut+.006,crown-faceh)
 face=Face(d,z0,ctr[1]);face.h=crown-z0
 bp,bf=p.copy(),list(f)
 integ,ifaces=face.fullhead(M,p,f,bids,a,ctr)
 face.features(M);face.hair(M);clo=body_garments(M,d,bp,bf,j,p_arm)
 M.join();assert np.isfinite(M.p).all() and np.isfinite(M.c).all()
 return M,d,j,morphs,clo,face
def write_asset(role,M,d,j,morphs,clo,face):
 o=OUT/role;o.mkdir(exist_ok=True)
 # preserve native per-component polygon cages as actual editable Blender polygon topology.
 np.savez_compressed(o/'geometry.npz',p=M.p.astype(np.float32),tri=M.t.astype(np.int32),c=M.c.astype(np.float32))
 rec=dict(role=role,design=d,morphs=morphs,sections=M.obj,polygons=M.poly,cloth_anchors=M.cloth_anchors,joints={k:v.tolist()for k,v in j.items() if k.startswith('joint-')},geometrySHA=hashlib.sha256(M.p.tobytes()+M.t.tobytes()).hexdigest(),counts=dict(vertices=int(len(M.p)),triangles=int(len(M.t)),nativePolygons=len(M.poly),quads=sum(len(f)==4 for f in M.poly)),bounds=[M.p.min(0).tolist(),M.p.max(0).tolist()],neck_plane=face.z0,garment=clo,scope='Authentic candidate native geometry; no user approval. Pose/finger/cloth/mouth dynamic validation required.')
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
