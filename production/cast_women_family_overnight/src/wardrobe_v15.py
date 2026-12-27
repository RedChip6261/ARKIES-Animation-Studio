"""Independent style-aware wardrobe and hair for the female / elder cohort.
Source topology and materials remain editable; no dynamic approval.
"""
from organic_cast import *
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

class SeniorFace(Face):
 def front(self,x,y):
  x=np.asarray(x);y=np.asarray(y);a=abs(x);f=super().front(x,y)
  # Thin temples and aged eyelid/cheek volumes within the connected cranial surface.
  f-=.0022*ga(a,.055,.015)*ga(y,.58,.11)
  f-=.0025*ga(a,.037,.018)*ga(y,.49,.05)
  f+=.0030*ga(a,.049,.023)*ga(y,.36,.085)
  f-=.0018*ga(a,.024,.010)*ga(y,.285,.08)
  return f
 def features(self,M):
  d=self.d;p=self.p;h=self.h;w=self.w
  for side in [-1,1]:
   M.section('Face • eye, lids, brow '+str(side))
   t=lin(84);s=sin(pi*t).clip(0,1);inner=.015*(w/.082);ew=.041*(w/.082)*p['eye'];x=side*(inner+ew*t)
   sl=p['eyeslope']*.12*(t-.5)
   mid=.478+.008*(t-.5)+sl
   up=mid+.032*p['eye']*s**.86
   lo=mid-.024*p['eye']*s**.83
   b=lin(31)[:,None];yy=lo*(1-b)+up*b
   dep=.0006+.0017*s+.0024*sin(pi*b)*s
   q=self.point(x,yy,dep)
   irx=inner+ew*.56;iry=.478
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
   bx=side*(inner-.002+(ew+.004)*t);by=up+.032+.006*sin(pi*t)+p['brow']*.023*(t-.5)
   by+=(-.012 if d['costume']=='royal' else .003)*t
   wide=(.0030+.0055*sin(pi*t)**.85)*s**.47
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
  x=a*w*.33*p['mouth'];mid=.218-.006*a*a+(p['brow']+.02)*.020*a*a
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
  if d['hair_style'] in ['part','healer_bun']:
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

def section_torso(p,z,H):
 q=p[(abs(p[:,2]-z)<.025)&(abs(p[:,0])<.145*H)]
 if len(q)<8:q=p[np.argsort(abs(p[:,2]-z)+np.maximum(0,abs(p[:,0])-.145*H)*3)[:28]]
 cy=(q[:,1].max()+q[:,1].min())/2
 rx=max(abs(q[:,0]));ry=max(abs(q[:,1]-cy))
 fac=max(1,np.max(np.hypot(q[:,0]/max(rx,.01),(q[:,1]-cy)/max(ry,.01))))
 return rx*fac,ry*fac,cy
def skin_shell(M,p,faces,field,colour,name,out=.007):
 n=normals(p,faces);vals=field(p);pv=[];fn=[];index={};c=[]
 def add(q):
  k=tuple(np.round(q,7))
  if k not in index:index[k]=len(pv);pv.append(q)
  return index[k]
 for f in faces:
  f=np.array(f);ps=p[f]+out*n[f];ds=vals[f];vs=[]
  for a in range(len(f)):
   b=(a+1)%len(f);i=ds[a]>=0;j=ds[b]>=0
   if i:vs.append(ps[a])
   if i!=j:vs.append(ps[a]+(ps[b]-ps[a])*(ds[a]/(ds[a]-ds[b])))
  if len(vs)>2:
   ids=list(dict.fromkeys(add(q) for q in vs))
   if len(ids)>2:fn.append(ids)
 if not pv:raise ValueError('empty cloth')
 pp=np.array(pv)
 col=grad(colour,'847a68',.10+.07*np.sin(35*pp[:,2]+5*pp[:,0])**2)
 M.section(name);M.addpoly(pp,fn,col,1)
 return pp,fn

def actual_dhoti(M,d,body,waist,low,H,pal):
 """Single pair-of-pants quad topology: two draped leg openings and one shared
 waist loft with a continuous inner crotch bridge. No detached skirt panels."""
 N=88;ang=wheel(N)[None,:];n=N//2;zjoin=waist-.116*H
 if d['costume']=='farmer':zjoin=waist-.105*H
 zjoin=max(zjoin,low+.045);t=lin(68)[:,None];zz=low+(zjoin-low)*t[:,0]
 points=[];faces=[];colours=[];rings=[]
 # Use only scalar fold modulation extracted from the locked approved costume
 # construction; never copy its geometry, pose, proportions or face.
 from scipy.ndimage import zoom
 patterns=np.load(Path(__file__).resolve().parents[1]/'work/approved_cloth_scalar_patterns.npz')
 for side in [-1,1]:
  rows=[]
  for z0 in zz:
   sel=body[(abs(body[:,2]-z0)<.014)&(side*body[:,0]>.009)]
   if len(sel)<8:sel=body[(abs(body[:,2]-z0)<.032)&(side*body[:,0]>.009)]
   x0=(sel[:,0].min()+sel[:,0].max())/2;y0=(sel[:,1].min()+sel[:,1].max())/2
   rx=max(abs(sel[:,0]-x0));ry=max(abs(sel[:,1]-y0))
   fac=max(1,float(np.max(np.hypot((sel[:,0]-x0)/max(rx,.001),(sel[:,1]-y0)/max(ry,.001)))))
   rows.append([x0,y0,rx*fac,ry*fac])
  rows=gaussian_filter1d(np.array(rows),3,axis=0);cx,cy,rx0,ry0=np.moveaxis(rows[:,None,:],-1,0)
  # Cloth hangs fuller at the upper leg and gathers subtly near its hem.
  # Inner bulge constrained by the exact separation of the two limbs.
  fullness=.013+.036*sin(pi*t)**1.2+.020*ga(t,.72,.24)+.010*sm(.78,.97,t)
  pat=zoom(patterns['radial_0' if side>0 else 'radial_1'],(len(zz)/70,N/48),order=1)
  pat=pat[:len(zz),:N];assert pat.shape==(len(zz),N)
  fold=.010+.026*pat+.005*(.5+.5*cos(ang*7+4*t+sin(ang*2)))**2;fold*=.40+.60*sin(pi*t)**.6
  outer=sm(-.15,.58,side*sin(ang));inner=1-outer
  rx=rx0+fullness+fold;ry=ry0+fullness*.66+fold
  xx=cx+rx*sin(ang)
  # Preserve inner leg separation, while the shared top crotch closes naturally.
  xx=side*np.maximum(side*xx, .004+0*t+0*ang)
  yy=cy-ry*cos(ang)
  # Irregular continuous fabric rise at groin; the earlier perfectly level
  # upper tube seam read as a rectangular pasted apron. Both outer and inner
  # arcs share these native vertices with the waist loft/crotch bridge.
  upperwave=sm(.76,1,t)*(.018*cos(ang+side*.58)-.025*ga(np.arctan2(np.sin(ang),np.cos(ang)),0,.48)+.008*sin(ang*3))
  q=v(xx,yy,zz[:,None]+.003*sin(ang*4)*(1-t)**3+upperwave)
  # Broad genuine diagonal fabric folds and subtle edge stripes.
  c=grad(pal[0] if d['costume']=='ascetic' else pal[1],'706c64',.14*(.5+.5*cos(ang*8+2*t))+.06*ga(sin(ang),.9,.35))
  border=sm(.012,.005,t)+sm(.07,.055,t)*sm(.015,.029,t);c=grad(c,pal[2],border+0*ang)
  ofs=len(points);points.extend(q.reshape(-1,3));colours.extend(np.broadcast_to(c,q.shape).reshape(-1,3));
  for j in range(len(zz)-1):
   for k in range(N):faces.append([ofs+j*N+k,ofs+j*N+(k+1)%N,ofs+(j+1)*N+(k+1)%N,ofs+(j+1)*N+k])
  rings.append(list(range(ofs+(len(zz)-1)*N,ofs+len(zz)*N)))
 l,r=rings
 # Left inner half goes from front to back through positive x; right inner
 # half goes front to back through negative x (reverse angle). Connect only
 # the inner arcs; outside boundary stays one continuous loop.
 inner_l=l[:n+1];inner_r=[r[(-k)%N]for k in range(n+1)]
 for j in range(n):faces.append([inner_l[j],inner_l[j+1],inner_r[j+1],inner_r[j]])
 boundary=[l[0]]+[l[k]for k in range(N-1,n-1,-1)]+[r[n]]+[r[k]for k in range(n-1,-1,-1)]
 # The boundary is the shared actual top of both leg tubes and crotch bridge.
 # Loft to measured waist ellipse in consistent angular order; no duplicated seam.
 q0=np.asarray(points)[boundary];cent=q0.mean(0);a=np.unwrap(np.arctan2(q0[:,0],-(q0[:,1]-cent[1])));K=len(a)
 # The boundary progression traverses left, back, right, front; align target
 # angular positions with this traversal without splicing unrelated panels.
 aa=a.copy()
 ztop=waist+.022;rx,ry,cy=section_torso(body,waist,H);rx+=.017;ry+=.018
 target=v(rx*sin(aa),cy-ry*cos(aa),np.full(K,ztop));loft=[];prev=boundary
 for u in lin(42)[1:]:
  q=mix(q0,target,sm(0,1,u));q[:,2]=q0[:,2]*(1-u)+ztop*u
  # Exact intermediate hip envelope, not a rectangular interpolated slab;
  # the previous trial showed a rear skin hole halfway to the waist.
  rx1,ry1,cy1=section_torso(body,float(q[:,2].mean()),H)
  ang2=np.arctan2(q[:,0],-(q[:,1]-cy1));rad=np.hypot(q[:,0],q[:,1]-cy1)
  req=1/np.sqrt((np.sin(ang2)/(rx1+.016))**2+(np.cos(ang2)/(ry1+.017))**2)
  # Smooth asymmetric drape and actual folded central cloth at the front.
  pleat=.011*(.5+.5*cos(ang2*13+u*2+sin(ang2*3)))**2*sin(pi*u)**.6
  frontfold=.023*ga(np.arctan2(np.sin(ang2+.21-.34*u),np.cos(ang2+.21-.34*u)),0,.27)*sin(pi*u)**.90
  rad=np.maximum(rad,req*sm(0,.11,u)+rad*(1-sm(0,.11,u)))+pleat+frontfold
  q[:,0]=rad*np.sin(ang2);q[:,1]=cy1-rad*np.cos(ang2)
  curr=list(range(len(points),len(points)+K));points.extend(q);cl=grad(pal[0]if d['costume']=='ascetic' else pal[1],'918273',.10*(.5+.5*cos(ang2*13+u*2))+.04*ga(sin(ang2),.9,.3))
  colours.extend(cl);loft.append(q)
  for j in range(K):k=(j+1)%K;faces.append([prev[j],prev[k],curr[k],curr[j]])
  prev=curr
 pts=np.asarray(points);M.section('Wardrobe • continuous axial quad skirt-dhoti, woven hem');M.addpoly(pts,faces,np.asarray(colours),1)
 # Exact top waist ring and complete vertex envelope reused in shoulder drape.
 return np.asarray(loft),pts

def makecloth(M,d,p,faces,j):
 H=d['height'];pal=d['palette'];sty=d['costume'];skin=d['skin']
 # Classify source skin against the actual subject's limb axes; exclude
 # dangling hands and forearms from every lower cloth envelope. Earlier
 # radial sections admitted hands in thin subjects and produced balloon hips.
 def segdist(q,a,b):
  v=b-a;t=np.clip((q-a)@v/max(1e-12,v@v),0,1);return np.linalg.norm(q-a-t[:,None]*v,axis=1)
 jp=j['joint-pelvis'];jn=j['joint-neck'];torso=segdist(p,jp,jn)
 arms=np.full(len(p),np.inf);legs=np.full(len(p),np.inf)
 for side in ['l','r']:
  for a,b in [('shoulder','elbow'),('elbow','hand'),('hand','hand-2')]:arms=np.minimum(arms,segdist(p,j['joint-'+side+'-'+a],j['joint-'+side+'-'+b]))
  for a,b in [('upper-leg','knee'),('knee','ankle')]:legs=np.minimum(legs,segdist(p,j['joint-'+side+'-'+a],j['joint-'+side+'-'+b]))
 body_profile=p[np.minimum(torso,legs)*.85<arms]
 hip=j['joint-pelvis'][2];waist=hip+.055*H;neck=j['joint-neck'][2];shoulder=j['joint-l-shoulder'][2];sw=abs(j['joint-l-shoulder'][0]);ankle=j['joint-l-ankle'][2];knee=j['joint-l-knee'][2]
 iswrap=sty in ['movement_sari','sari','patient','ascetic','mountain']
 isbare=sty=='ascetic';armor=sty=='armor';child=sty=='child_tunic'
 # Garment top cut on original connected skin: smoothly clipped at sleeve and curved neckline.
 if not isbare:
  sleeveh=.081 if sty in ['movement_sari','sari','child_tunic'] else .15 if sty in ['patient','healer','mountain'] else .065 if armor else .11
  low=waist-.042
  def mask(q):
   x,y,z=q.T;ax=abs(x)
   collar=neck-.060*H+.054*H*sm(.015*H,.072*H,ax)+.018*H*sm(-.03,.035,y)
   arms=shoulder-sleeveh*H+.20*(ax-sw)
   arm_field=(z-arms)+.28*H*(1-sm(sw*.70,sw*1.22,ax))
   return np.minimum(np.minimum(z-low,collar-z),arm_field)
  topclr=pal[1] if iswrap else pal[0]
  skin_shell(M,p,faces,mask,topclr,'Wardrobe • fitted choli/tunic with real clipped sleeve neckline',.0105 if armor else .009)
 # Lower wrap radius derives torso/leg center not arm envelope. Use measured hip
 # and smooth fixed-tail gravity drape. Closed circumference, no overlapping seam.
 low=ankle+.025
 if sty=='movement_sari':low=ankle+.115
 elif sty=='ascetic':low=ankle+.13
 elif sty=='farmer':low=knee-.018*H
 elif sty=='child_tunic':low=hip-.125*H
 elif sty=='armor':low=knee+.005
 elif sty=='healer':low=ankle+.15
 zz=np.linspace(low,waist+.025,102);a=wheel(144)[None,:];u=lin(len(zz))[:,None]
 # only lower body; cap section to reject hand silhouette completely and never
 # inflate around a near-hip hand.
 rows=np.array([section_torso(body_profile,float(z),H)for z in zz])
 hiprow=section_torso(body_profile,waist,H);hipw=hiprow[0];hipd=hiprow[1]
 # make radial outline anchored to body hips. Radius at each z must retain clearance.
 fl= .017 if sty=='movement_sari' else .038 if sty in ['sari','patient','mountain']else .024
 radii=[]
 for z,(rx,ry,cy) in zip(zz,rows):
  t=(z-low)/(waist+.025-low)
  # reject arm outliers and keep a gentle expanding skirt towards bottom
  rx=max(rx,hipw*.89);ry=max(ry,hipd*.81)
  taper=(1-t)**.8
  r0=hipw*.98+fl*taper
  r1=hipd*.91+.014*taper
  radii.append([max(rx+.018,r0+.018),max(ry+.014,r1+.014),cy])
 raw=np.array(radii); radii=gaussian_filter1d(raw,6,axis=0); radii[:,:2]=gaussian_filter1d(maximum_filter1d(raw[:,:2],size=13,axis=0),5,axis=0)+.010
 rx,ry,cy=np.moveaxis(radii[:,None,:],-1,0)
 # actual broad folds at front and asymmetrically down sides, gentle minimum
 front=sm(.25,.90,cos(a));pleat=.006*(.5+.5*cos(a*13+u*.4+sin(a*3)))**2
 pleat+=.007*front*(.5+.5*cos(a*23-.9*u))**2
 pleat*=1-.66*sm(.87,1,u)
 q=v((rx+pleat)*sin(a),cy-(ry+pleat)*cos(a),zz[:,None]+.002*sin(a*5)*(1-u)**4)
 base=pal[0] if iswrap or child else pal[1]
 c=grad(base,'524e49',.115*(.5+.5*cos(a*13+u*.4))+0*u)
 stripe=sm(.010,.002,u)+sm(.074,.060,u)*sm(.018,.032,u)
 c=grad(c,pal[2],stripe)
 if sty in ['sari','movement_sari','patient']:
  pat=(np.maximum(0,cos(a*13))*np.maximum(0,cos(2*pi*(u*10+a*.35))))**26
  c=grad(c,pal[2],pat*.67)
 if sty in ['ascetic','farmer']:
  q,skirt_points=actual_dhoti(M,d,body_profile,waist,low,H,pal);skirt_q=skirt_points.copy();a=wheel(q.shape[1])[None,:]
 else:
  M.section('Wardrobe • continuous axial quad skirt, woven hem');M.patch(q,c,1);skirt_q=q.copy()
 # actual modest leg coverings underneath movement wrap or tunic
 if sty in ['armor','child_tunic','farmer']:
  def lm(q):
   x,y,z=q.T
   return np.minimum(np.minimum(z-(ankle+.026),waist+.02-z),.145*H-abs(x))
  skin_shell(M,p,faces,lm,pal[1],'Wardrobe • modest lower leg cotton',.009)
 # belt fitted to actual upper skirt last ring (identical silhouette)
 belt=q[-1];cen=belt.mean(0);rad=unit(belt-cen);rad[:,2]=0
 t=lin(12)[:,None];beltq=belt[None]+rad[None]*.0035
 beltq=beltq+v(0*t,0*t,-.016+.025*t)[:,None,:] if False else beltq+np.stack([np.zeros(len(t)),np.zeros(len(t)),np.linspace(-.016,.013,len(t))],axis=1)[:,None]
 c=grad(pal[1],pal[2],(ga(t,.11,.055)+ga(t,.88,.055))+0*a)
 M.section('Wardrobe • fitted waist edging');M.patch(beltq,c,1)
 # continuous shoulder cloth: arc/neck anchored by torso outer envelope rather than
 # isolated front/back strips or floating panel. Cross-section direction wrapped on body.
 if iswrap or sty in ['healer','farmer']:
  zhi=shoulder+.025
  za=np.linspace(waist-.03,zhi,70)
  ts=np.array([section_torso(body_profile,float(z),H)for z in za]);ts=gaussian_filter1d(ts,2.5,axis=0)
  # first profile at waist exactly matches upper skirt. Last shoulder ring follows
  # actual shoulder width not face/neck to prevent stand-off.
  ts[:4,:2]=mix(ts[:4,:2],radii[-1,:2],lin(4)[::-1,None])
  tp=PchipInterpolator(za,ts,axis=0)
  def surf(z,a,extra):
   rr=tp(np.clip(z,za[0],za[-1]));r1,r2,center=np.moveaxis(rr,-1,0)
   # upper torso body-supported sightline
   return v((r1+.013+extra)*sin(a),center-(r2+.014+extra)*cos(a),z)
  # Continuous, body-conforming pallu. The middle section is a convex ray
  # cast across the exact shoulder slice; front and rear sections meet its
  # endpoint rings exactly, avoiding a folded-over ribbon or floating loop.
  from scipy.spatial import ConvexHull
  n1,n2,n3,nc=100,64,96,73
  w=lin(nc)[None,:];cross=w-.5;scale=H/1.65
  shoulder_center=sw*.75;shwidth=.070*scale if sty in ['ascetic','healer','farmer'] else .092*scale
  shx=shoulder_center+shwidth*cross[0];zjoin=shoulder-.024
  crest=[];theta=np.linspace(0,pi,n2)
  for xx in shx:
   p2=p[(abs(p[:,0]-xx)<.018)&(p[:,2]>zjoin-.075)&(p[:,2]<neck+.001)][:,1:3]
   hull=ConvexHull(p2); planes=hull.equations
   # At a fixed z slice derive center and extreme ray intersections from the hull.
   ay=planes[:,0];cz=planes[:,1]*zjoin+planes[:,2]
   lo=max(-cc/aa for aa,cc in zip(ay,cz) if aa<-.0001);hi=min(-cc/aa for aa,cc in zip(ay,cz) if aa>.0001);cy=(lo+hi)/2
   c=np.array([cy,zjoin]);directions=np.column_stack([-np.cos(theta),np.sin(theta)])
   den=directions@planes[:,:2].T;dist=-(planes[:,:2]@c+planes[:,2]);rad=np.min(np.where(den>1e-7,dist[None,:]/np.maximum(den,1e-7),1e9),axis=1)
   rad=np.maximum(rad,.002)+.023
   yz=c[None]+rad[:,None]*directions
   crest.append(np.column_stack([np.full(n2,xx),yz]))
  crest=np.array(crest).transpose(1,0,2)
  crest=gaussian_filter1d(gaussian_filter1d(crest,2.3,axis=0),1.4,axis=1)
  # Front and rear material follow exact skin/cardinal support. At shoulder join,
  # blend to the same crested ring so cloth is one uninterrupted grid.
  # Barycentric sampling of the source mesh faces, not merely nearest vertices,
  # keeps actual chest and rear cloth against complete continuous body surface.
  inface=[f for f in faces if waist-.35 < p[np.asarray(f),2].mean() < neck+.025 and abs(p[np.asarray(f),0].mean())<sw*1.30]
  tris=np.array([[f[0],f[k],f[k+1]] for f in inface for k in range(1,len(f)-1)])
  tp=p[tris];samples=[(1-u-v)*tp[:,0]+u*tp[:,1]+v*tp[:,2] for u in np.linspace(0,1,7) for v in np.linspace(0,1-u,7)]
  body=np.vstack(samples+[skirt_q.reshape(-1,3)])
  tree=cKDTree(body[:,[0,2]])
  def vertical(back=False):
   t=lin(n3 if back else n1)[:,None]
   if back:
    x=PchipInterpolator([0,.24,1],[shoulder_center,shoulder_center*.97,shoulder_center*.61])(t)
    width=PchipInterpolator([0,.35,1],[shwidth,.14*scale,.17*scale])(t)
    z=zjoin+(waist-.27-zjoin)*t;anchor=crest[-1]
   else:
    x=PchipInterpolator([0,.19,.55,1],[-.077*scale,-.067*scale,.019*scale,shoulder_center])(t)
    width=PchipInterpolator([0,.2,.62,1],[.11*scale,.14*scale,.174*scale,shwidth])(t)
    z=waist+.025+(zjoin-waist-.025)*t;anchor=crest[0]
    z=z-.075*np.sin(np.pi*t)*cross
   x=x+width*cross;z=z+0*cross
   query=np.column_stack([x.ravel(),z.ravel()]);dw,ix=tree.query(query,k=28);vv=body[ix,1]
   y=np.max(vv,axis=1)if back else np.min(vv,axis=1)
   sign=1 if back else -1;y=y.reshape(x.shape)+sign*.030
   raw=y.copy()
   # Weighted smoothing gives continuous woven surface, with gravity free end.
   y=gaussian_filter1d(gaussian_filter1d(y,3.5,axis=0),2,axis=1)
   # Conservative anti-penetration: retain all actual surface support, smoothly
   # propagated across neighbouring fabric rows so isolated spikes cannot snag.
   env=sign*gaussian_filter1d(gaussian_filter1d(maximum_filter1d(sign*raw,5,axis=0),2.0,axis=0),1.2,axis=1)
   y=sign*np.maximum(sign*y,sign*env)
   y+=sign*.0028*(.5+.5*np.cos(w*6*pi+t*.8))**2
   if back:
    # rear tail hangs approximately vertical below the upper back, clearing the
    # waist and maintaining silhouette rather than clinging to every rib.
    free=sm(.50,.95,t);y=mix(y,np.maximum(y,y[0]+.024),free)
   q=v(x,y,z)
   weight=sm(.19,0,t)if back else sm(.81,1,t)
   delta=anchor-q[0]if back else anchor-q[-1]
   q+=weight[:,:,None]*delta[None]
   # Away from crest itself, preserve support even after endpoint alignment.
   blend=sm(.02,.14,t) if back else sm(.98,.86,t)
   q[:,:,1]=mix(q[:,:,1],sign*np.maximum(sign*q[:,:,1],sign*raw),blend)
   return q
  front=vertical(False);rear=vertical(True)
  Q=np.concatenate([front,crest[1:-1],rear],axis=0);tt=lin(len(Q))[:,None]
  cl=grad(pal[0] if sty not in ['ascetic','mountain','healer','farmer'] else pal[1],pal[2],.10*(.5+.5*cos(w*5*pi))+0*tt)
  trim=sm(.05,.013,w)+sm(.95,.987,w);trim=np.maximum(trim,sm(.935,.96,tt))
  cl=grad(cl,pal[2],trim); motif=(np.maximum(0,cos(w*9*pi))*np.maximum(0,cos(tt*16*pi)))**22;cl=grad(cl,pal[2],motif*.38)
  M.section('Wardrobe • single continuous shoulder-to-back drape with woven border');M.patch(Q,cl,1,False)
 # Accessories attached to real garment surface (not floating)
 if sty=='movement_sari':
  # scroll case hung from hip, as canonical; mirror available as separate prop later
  C=skirt_q[-10,28]+np.array([.018,-.006,-.055]);M.section('Ila • hip scroll case')
  path=np.stack([C+[0,0,-.055],C+[0,0,.065]])
  M.tube(path,.0185,'635a54',1,16,normal=(0,1,0))
  for z in [-.052,.06]:ring(M,C+[0,0,z],(0,0,1),.019,.0025,pal[2],2,n=32,k=7)
 if sty=='armor':
  # sculpted layered armor surface with patterned scales, not weapon geometry
  def platefield(q):
   x,y,z=q.T;ax=abs(x)
   return np.minimum(np.minimum(z-waist-.035,shoulder+.018-z),sw*1.06-ax)
  skin_shell(M,p,faces,platefield,'24463e','Vishakha • shaped dark torso armour shell',.026)
  for i in range(4):
   bb=waist+.065+.035*i
   # shallow stylized scallop plating over anterior actual skin envelope
   a=np.linspace(-.78,.78,44);r=section_torso(body_profile,bb,H)
   pts=v((r[0]+.024)*sin(a),r[2]-(r[1]+.034)*cos(a),bb+.007*cos(7*a))
   M.section('Vishakha • armor scallop seams');M.tube(pts,.0021,'72916a',1,7)
  C=np.array([.0,surface_y(p,0,neck-.17,True)-.028,neck-.17]);M.section('Vishakha • antidote pendant')
  M.ball(C,[.012,.012,.025],'7caa71',1,n=26,m=20);M.ball(C+[0,0,.025],[.007,.007,.006],'b8b28c',2,n=20,m=12)
 if d['sex']=='female' and sty in ['movement_sari','sari','patient']:
  for side in ['l','r']:
   C=j['joint-'+side+'-hand'];axis=unit(j['joint-'+side+'-elbow']-C)
   M.section('Wardrobe • small fitted wrist bangles')
   for k in range(2):ring(M,C+axis*(.013+.006*k),axis,.024 if H>1.55 else .022,.0017,pal[2],2,n=36,k=8)
 if sty=='ascetic':
  # healed scars lightly painted in connected body shading by geometry-following parallel ridge
  for i in range(3):
   t=lin(22);x=-.047-.035*t-.006*i;z=shoulder-.075-.09*t+.012*i;y=np.array([surface_y(p,xx,zz,True)for xx,zz in zip(x,z)])-.001
   M.section('Tata • old healed burn line');M.tube(v(x,y,z),.0017*sin(pi*t)**.6+.0001,'8d614e',1,6)
 return dict(waist=float(waist),hem=float(low),shoulder=float(shoulder),native='physical fitted blouse and regular quads with material-controlled borders')

def own_hair(F,M):
 d=F.d;style=d['hair_style'];hair=d['hair'];M.section('Hair • individual sculpted scalp')
 # receding / bald temples distinct from full braided scalp.
 a=wheel(128)[None,:];fr=cos(a)
 if style in ['receding','bald_fringe']:
  # Tapered real hair strands rooted directly into the connected scalp; no
  # separate flat white foundation sheet. A soft grey root tint lives on the
  # same head surface, eliminating the glued temple-pad silhouette.
  rng=np.random.default_rng(749 if style=='receding' else 3202);skin=M.ps[0];color=M.cs[0];yn=(skin[:,2]-F.z0)/F.h
  aa=np.mod(np.arctan2(skin[:,0],F.cy-skin[:,1]),2*pi);dist=np.minimum(aa-.98,2*pi-.98-aa);fade=sm(0,.28,dist)
  low=.44+.07*cos(aa)+.08*(1-fade);high=low+.02+fade*(.22+.07*(1-cos(aa)))
  tint=sm(low-.023,low+.025,yn)*sm(high+.028,high-.023,yn)*fade
  color[:]=mix(color,grad(hair,'817972',.24),(tint*.76)[:,None]);M.cs[0]=color
  for k in range(190):
   a0=rng.uniform(1.00,2*pi-1.00);t=lin(25);fade=float(sm(0,.30,min(a0-.98,2*pi-.98-a0)));y0=.44+.07*cos(a0)+.08*(1-fade);h=.017+fade*(.22+.07*(1-cos(a0)))
   yy=y0+h*(rng.uniform(.02,.12)+rng.uniform(.74,.90)*t);pp=F.surface(a0+rng.uniform(-.045,.045)*sin(pi*t),yy,.0005+.0021*sin(pi*t)*fade)
   co=grad(hair,'8c8277',rng.uniform(.20,.60));M.tube(pp,.00033*sin(pi*t)**.72+.00006,co,4,5,normal=(0,1,0))

 else:
  base=.34+.407*sm(-.24,.97,fr)
  if style in ['loose_braid','mother_braid']:base-=.027*ga(sin(a),.50,.5)
  if style=='battle_braid':base+=.038
  if style=='tuft':base-=.075*cos(3*a)*sm(.2,.92,fr)
  u=lin(67)[:,None];yy=base*(1-u)+.997*u
  rad=.0035+.0103*sin(pi*u)**.75
  q=F.surface(a,yy,rad)
  cl=grad(hair,'8a8278' if style=='silver_bun' else '59423e',.14*cos(a*15+u*8)**2+.07*sm(.70,.98,u))
  M.patch(q,cl,4)
  # Controlled layered curvature over crown, termination at hairline and behind ear.
  for side in [-1,1]:
   for k in range(9):
    t=lin(50)[:,None];w=lin(17)[None,:]*2-1
    a0=side*(.09+.012*k);a1=side*(1.15+1.70*k/8)
    aa=a0+(a1-a0)*sm(0,1,t)+w*.17*sin(pi*t)**.5
    ys=.78+.02*k+( .57+.019*k-.78-.02*k)*t+.105*sin(t*pi)
    ys=ys+0*w
    rad=.0045+.0048*sin(pi*t)+.0074*sin(pi*t)**.64*np.sqrt(np.clip(1-w*w,0,1))
    q=F.surface(aa,ys,rad)
    cl=grad(hair,'c6b9a8' if style=='silver_bun' else '69534b',.11+.19*ga(w,-.25,.34)*sin(pi*t))
    M.patch(q,cl,4,False)
 # hair styles actually separate lengths, braids, tied buns.
 ctr=np.array([0,F.cy+.073,F.z0+F.h*.50])
 if style in ['silver_braid','mother_braid','loose_braid','battle_braid']:
  L=.47 if style=='silver_braid' else .37 if style=='mother_braid' else .37 if style=='battle_braid' else .42
  t=lin(110);side=.015 if style=='battle_braid' else -.020
  p=ctr+v(side*sin(t*pi*.65),.010+.02*t+.035*sin(pi*t),-L*t)
  rr=(.023 if style!='battle_braid' else .017)*(1-.66*t)
  M.section('Hair • three woven braids with tapered tail')
  for k in range(3):
   ang=2*pi*(t*7.5+k/3);path=p+v(rr*.52*cos(ang),rr*.64*sin(ang),.0012*cos(ang))
   M.tube(path,rr*.62,grad(hair,'655048',.12+.12*cos(ang)**2),4,14,normal=(0,-1,0))
  if style=='silver_braid':
   a=2*pi*(t*7.5+.15);M.tube(p+v(rr*.99*cos(a),rr*1.01*sin(a),0*t),.0015,'cfdcdd',2,7,normal=(0,-1,0))
  ring(M,p[-7],(0,0,1),float(rr[-7])*.93,.0027,d['palette'][2],2,n=44,k=7)
 if style in ['low_bun','silver_bun','healer_bun']:
  ctr=ctr+[0,.015,.015 if style=='healer_bun' else -.004];rr=.038 if style=='healer_bun' else .047
  M.section('Hair • woven bun')
  # actual plait loops wrapping spherical bun
  M.ball(ctr,[rr,rr*.69,rr*.76],hair,4,n=56,m=33)
  for k in range(9):
   t=lin(60);aa=2*pi*t+k*.64
   p=ctr+v(rr*.97*cos(aa)*sin(pi*t)**.4,rr*.70*sin(aa)*sin(pi*t)**.4,rr*.68*cos(pi*t))
   M.tube(p,.0033*sin(pi*t)**.55+.0004,grad(hair,'e1d3b9' if style=='silver_bun' else '8e7468',.15),4,8,normal=(0,-1,0))
 if style in ['receding','bald_fringe']:
  # Tata's canonical white stubble: small irregular tapered strands rooted in
  # the actual face surface, not long pasted parallel lines. Elder's distinct
  # shaped beard has volumetric curve around the lower jaw.
  rng=np.random.default_rng(730 if style=='receding' else 1103)
  if style=='bald_fringe':
   # Beard grows along the jaw and cheeks, not a round neck pillow. Dense
   # connected skin tint plus short organically tapered fibers, with only
   # 3mm root lift and 8mm chin-tip length in the sculpted volume.
   M.section('Face • shaped elder beard and organic hair fibers')
   body=M.ps[0];color=M.cs[0];yn=(body[:,2]-F.z0)/F.h;az=np.arctan2(body[:,0],F.cy-body[:,1]);top=.194+.115*sm(.26,1.35,abs(az))
   mask=sm(.02,.065,yn)*sm(top+.016,top-.015,yn)*sm(1.50,1.33,abs(az));color[:]=mix(color,rgb('aea394'),(mask*.75)[:,None]);M.cs[0]=color
   aa=np.linspace(-1.40,1.40,120)[None,:];u=lin(48)[:,None];top=.190+.110*sm(.26,1.35,abs(aa))+.006*cos(aa*31);yy=.025+(top-.025)*u
   q=F.surface(aa,yy,.0009+.0038*sin(pi*u)**.64);q[:,:,2]-=.007*(1-u)**2*(.72+.28*cos(aa));
   cl=grad('aa9f90','dfd4c4',.20+.22*cos(aa*61+yy*90)**2);M.patch(q,cl,4,False)
   for k in range(520):
    a0=rng.uniform(-1.38,1.38);top=.190+.110*sm(.26,1.35,abs(a0));y0=rng.uniform(.045,top);t=lin(10);L=rng.uniform(.021,.069);yy=np.maximum(.010,y0-L*t);aa2=a0+rng.uniform(-.025,.025)*t
    rr=.0015+.004*sin(pi*np.clip((yy-.025)/(top-.025),0,1))**.7
    pp=F.surface(aa2,yy,rr);pp[:,2]-=.006*(1-np.clip((yy-.025)/(top-.025),0,1))**2
    M.tube(pp,.00028*sin(pi*t)**.65+.00005,grad('b7aa99','eee3d4',rng.uniform(.10,.75)),4,5,normal=(0,-1,0))

  else:
   M.section('Face • sparse irregular elderly stubble')
   # Warm grey shadow on integrated skin plus short, separately rooted hair fibers.
   body=M.ps[0];c=M.cs[0];yn=(body[:,2]-F.z0)/F.h;a=np.arctan2(body[:,0],F.cy-body[:,1]);front=sm(1.45,1.1,abs(a));mask=front*sm(.02,.075,yn)*sm(.31,.25,yn)*sm(.010,.028,abs(body[:,0]))
   c[:]=mix(c,rgb('74665e'),(mask*.24)[:,None]);M.cs[0]=c
   for k in range(560):
    a0=rng.uniform(-1.35,1.35);yn0=rng.uniform(.04,.28)
    if abs(a0)<.45 and yn0>.19:continue
    top=.16+.17*sm(.22,1.3,abs(a0))
    if yn0>top:continue
    t=lin(7);L=rng.uniform(.007,.026);yy=yn0-L*t;aa=a0+rng.uniform(-.012,.012)*t
    pp=F.surface(aa,yy,.0005+.0009*sin(pi*t));shade=grad('a99e91','e6dcd0',rng.uniform(.12,.66));M.tube(pp,.00015*sin(pi*t)**.6+.00005,shade,4,5,normal=(0,-1,0))
  # Real naturally tapered moustache strands, separate from the lip surface.
  M.section('Face • mature moustache fibers')
  for side in [-1,1]:
   for k in range(50):
    x0=side*(.003+.021*k/49);t=lin(9);yy=.258-.022*(k/49)**1.3-.014*t
    x=x0+side*.004*t;M.tube(F.point(x,yy,.0007+.0013*sin(pi*t)),.00025*sin(pi*t)**.6+.00006,grad('a89e91','e7ddca',.35+.27*rng.random()),4,5,normal=(0,-1,0))
 # understated bindi for adult saree wearers, younger Ila not forced
 if d['sex']=='female' and d['costume']=='sari':
  M.section('Face • small traditional kumkum');M.ball(F.point(np.array(.0),np.array(.71),.0015),[.0031,.0014,.0031],'a52b2d',1,n=26,m=17)

def build_own(role):
 d=D[role];M=NativeMesh();P,F,j,morphs=read_body(d)
 cut=j['joint-neck'][2]+d['height']*.005
 p,f,bids,a,ctr=clip_body(P,F,cut)
 crown=d['height'];z0=max(cut+.006,crown-crown/d['heads'])
 face=(SeniorFace if d['stage']=='elder' else Face)(d,z0,ctr[1]);face.h=crown-z0
 if d['stage']=='child':face.w*=1.23;face.dep*=1.18
 face.fullhead(M,p,f,bids,a,ctr);face.features(M);own_hair(face,M)
 if d['stage']=='elder':
  M.section('Face • age-specific delicate facial lines')
  for k in range(3):
   u=lin(60)*2-1;x=u*face.w*(.40+.055*k);y=.642+.045*k+.012*u*u
   face.rail(M,x,y,.00020*np.maximum(0,1-u*u)**.65,'895845',.00072,1)
  for side in [-1,1]:
   u=lin(40);corner=side*(.045+.015*u);ys=.493-.071*u
   face.rail(M,corner,ys,.00017*sin(pi*u),'895845',.0007,1)
   face.rail(M,side*(.026+.015*u),.345-.135*u,.00023*sin(pi*u),'8d5c4c',.00070,1)
 meta=makecloth(M,d,p,f,j);M.join()
 if role=='tata':
  # Actual coherent elderly posture warp; skin, garments, hair and joint
  # centres all move together rather than detached limbs/collar hacks.
  def stoop(q):
   q=np.array(q,copy=True);r=sm(j['joint-pelvis'][2],j['joint-neck'][2],q[...,2]);q[...,1]-=.064*r**1.35;q[...,2]-=.021*r*r
   return q
  M.p=stoop(M.p).astype('f');j={k:stoop(v) for k,v in j.items()};meta['pose']='coherent mild forward stoop; no locomotion test'
 assert np.isfinite(M.p).all()
 return M,d,j,morphs,meta,face
if __name__=='__main__':
 role=sys.argv[1];M,d,j,morphs,meta,face=build_own(role)
 o,rec=write_asset(role+'_dhoti_trial4',M,d,j,morphs,meta,face);render_sheets(role,M,d,face,o);print(role,rec['counts'],rec['geometrySHA'],flush=True)
