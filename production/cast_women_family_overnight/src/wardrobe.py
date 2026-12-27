"""Independent style-aware wardrobe and hair for the female / elder cohort.
Source topology and materials remain editable; no dynamic approval.
"""
from organic_cast import *
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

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

def makecloth(M,d,p,faces,j):
 H=d['height'];pal=d['palette'];sty=d['costume'];skin=d['skin']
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
 elif sty in ['farmer','child_tunic']:low=knee-.07*H
 elif sty=='armor':low=knee+.005
 elif sty=='healer':low=ankle+.15
 zz=np.linspace(low,waist+.025,102);a=wheel(144)[None,:];u=lin(len(zz))[:,None]
 # only lower body; cap section to reject hand silhouette completely and never
 # inflate around a near-hip hand.
 rows=np.array([section_torso(p,float(z),H)for z in zz])
 hiprow=section_torso(p,waist,H);hipw=hiprow[0];hipd=hiprow[1]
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
 base=pal[0] if iswrap else pal[1]
 c=grad(base,'524e49',.115*(.5+.5*cos(a*13+u*.4))+0*u)
 stripe=sm(.010,.002,u)+sm(.074,.060,u)*sm(.018,.032,u)
 c=grad(c,pal[2],stripe)
 if sty in ['sari','movement_sari','patient']:
  pat=(np.maximum(0,cos(a*13))*np.maximum(0,cos(2*pi*(u*10+a*.35))))**26
  c=grad(c,pal[2],pat*.67)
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
  ts=np.array([section_torso(p,float(z),H)for z in za]);ts=gaussian_filter1d(ts,2.5,axis=0)
  # first profile at waist exactly matches upper skirt. Last shoulder ring follows
  # actual shoulder width not face/neck to prevent stand-off.
  ts[:4,:2]=mix(ts[:4,:2],radii[-1,:2],lin(4)[::-1,None])
  tp=PchipInterpolator(za,ts,axis=0)
  def surf(z,a,extra):
   rr=tp(np.clip(z,za[0],za[-1]));r1,r2,center=np.moveaxis(rr,-1,0)
   # upper torso body-supported sightline
   return v((r1+.013+extra)*sin(a),center-(r2+.014+extra)*cos(a),z)
  # Reuse the verified native garment construction (NOT the approved person's
  # body/head) as a tailoring pattern. Adjust height, width and body radial
  # clearance for this identity, keeping a single shoulder-to-waist surface.
  # The source-grid quad drape is prior ARKIES V2: topology source preserved;
  # no Lakshmi face/body is imported.
  source=Path(__file__).resolve().parents[2]/'drape_fix/quad_trial/design.npz'
  donor=np.load(source)['pallu'].reshape(301,101,3)
  rowc=donor.mean(1,keepdims=True);scale=.91 if sty=='movement_sari'else .82 if sty in ['ascetic','healer','farmer']else 1.10 if sty=='mountain' else 1.0
  donor=rowc+(donor-rowc)*scale
  tt=lin(301)[:,None];w=lin(101)[None,:];cross=w-.5
  z=waist+(donor[:,:,2]-.94)*(zhi-waist)/(.131+.239)
  # Use torso / leg source centre, but never include arms in garment envelope.
  z=np.clip(z,waist-.34,zhi+.05)
  targetwidth=max(.23,2*sw);sx=targetwidth/.35
  # map source centres and same drape radial folds to target body proportions.
  cy=np.interp(z,np.linspace(low,waist+.025,len(radii)),radii[:,2])
  sourcecy=.028;Q=np.stack([donor[:,:,0]*sx,(donor[:,:,1]-sourcecy)*.97+cy,z],axis=-1)
  # Use actual lower-body shirt shell and source body for concise, physical
  # clearance in polar coordinates, analogous to the V2 valid sari loft.
  sel=p[(p[:,2]>waist-.42)&(p[:,2]<zhi+.035)&(abs(p[:,0])<sw*1.27)]
  sp=np.vstack([sel,skirt_q.reshape(-1,3)])
  center=np.interp(sp[:,2],np.linspace(low,waist+.025,len(radii)),radii[:,2])
  # upper center is the actual torso's slice centroid rather than skirt hip shape.
  upper=sp[:,2]>waist
  center[upper]=np.interp(sp[upper,2],za,ts[:,2])
  cy=np.interp(z,np.linspace(low,waist+.025,len(radii)),radii[:,2]);upper=z>waist;cy[upper]=np.interp(z[upper],za,ts[:,2])
  angle=np.arctan2(Q[:,:,1]-cy,Q[:,:,0]);sa=np.arctan2(sp[:,1]-center,sp[:,0])
  br=np.hypot(sp[:,0],sp[:,1]-center)
  coords=np.column_stack([sa*.14,sp[:,2]]);coords=np.vstack([coords,coords+[-2*pi*.14,0],coords+[2*pi*.14,0]])
  vals=np.tile(br,3);tree=cKDTree(coords)
  query=np.column_stack([angle.ravel()*.14,z.ravel()]);neigh=tree.query_ball_point(query,.017)
  support=np.array([max(vals[n]) if n else 0 for n in neigh]).reshape(z.shape)
  desired=np.hypot(Q[:,:,0],Q[:,:,1]-cy)
  # natural drape close to the fitted body; support plus clothing thickness.
  ease=.0135 if sty=='ascetic' else .021
  fitted=np.maximum(support+ease,np.minimum(desired,support+ease+.032))
  rad=np.where(support>.01,fitted,desired)
  rad=gaussian_filter1d(gaussian_filter1d(rad,8.0,axis=0),4.0,axis=1)
  # preserve macro fold and eliminate isolated support spikes; outward small margin
  req=gaussian_filter1d(gaussian_filter1d(maximum_filter1d(support,size=13,axis=0),5,axis=0),3,axis=1)
  rad=np.maximum(rad,np.where(req>.022,req+ease+.008,0))
  # above shoulder keep donor crest, since radial data has no torso to adhere to
  m=sm(zhi-.035,zhi+.008,z)
  rad=m*desired+(1-m)*rad
  Q=v(rad*cos(angle),cy+rad*sin(angle),z)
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
   a=np.linspace(-.78,.78,44);r=section_torso(p,bb,H)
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
   t=lin(22);x=.047+.035*t+.006*i;z=shoulder-.075-.09*t+.012*i;y=np.array([surface_y(p,xx,zz,True)for xx,zz in zip(x,z)])-.001
   M.section('Tata • old healed burn line');M.tube(v(x,y,z),.0017*sin(pi*t)**.6+.0001,'8d614e',1,6)
 return dict(waist=float(waist),hem=float(low),shoulder=float(shoulder),native='physical fitted blouse and regular quads with material-controlled borders')

def own_hair(F,M):
 d=F.d;style=d['hair_style'];hair=d['hair'];M.section('Hair • individual sculpted scalp')
 # receding / bald temples distinct from full braided scalp.
 a=wheel(128)[None,:];fr=cos(a)
 if style in ['receding','bald_fringe']:
  # only posterior and temple hair, not dark cap across bald crown
  aa=np.linspace(.92,2*pi-.92,120)[None,:];u=lin(44)[:,None]
  lo=.43+.095*cos(aa);hi=.72+.12*(1-cos(aa))/2
  yy=lo+(hi-lo)*u
  q=F.surface(aa,yy,.002+.004*sin(pi*u));cl=grad(hair,'e3d4c0',.10+.15*cos(aa*19+u*7)**2)
  M.patch(q,cl,4,False)
  for k in range(35):
   a0=.94+(2*pi-1.88)*k/34;t=lin(44);y=.46+(.28+.038*cos(a0))*t
   pp=F.surface(a0+.075*sin(pi*t),y,.003+.002*sin(pi*t))
   M.tube(pp,.00085*sin(pi*t)**.41+.00015,grad(hair,'ebe1d4',.22+.18*cos(t*pi)**2),4,6,normal=(0,1,0))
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
  # separately contoured white beard clings to jaw; Tata is stubble not a plate.
  M.section('Face • naturally growing white stubble')
  y=lin(48)[:,None];a=np.linspace(-1.22,1.22,96)[None,:]
  yy=.043+(.24+.09*np.abs(a)/1.22)*y
  r,_,_=np.moveaxis(F.widths(yy),-1,0);x=r*sin(a)
  depth=.0018*(sin(y*pi)**.5)+.0004
  if style=='bald_fringe':depth+=.0035*sin(y*pi)
  q=F.point(x,yy,depth)
  col=grad('b8b0a1','efe2ca',.12+.20*cos(a*41+yy*40)**2)
  if style=='bald_fringe':M.patch(q,col,4,False)
  for k in range(48):
   a0=-1.14+2.28*k/47;t=lin(25);y=.06+(.18+.08*abs(a0))*t
   x=F.widths(y)[:,0]*sin(a0+.02*sin(t*4))
   M.tube(F.point(x,y,.0007 if style=='receding'else .004),.00028*sin(pi*t)**.65+.00003,'d4c9b6',4,5,normal=(0,-1,0))
 # understated bindi for adult saree wearers, younger Ila not forced
 if d['sex']=='female' and d['costume']=='sari':
  M.section('Face • small traditional kumkum');M.ball(F.point(np.array(.0),np.array(.71),.0015),[.0031,.0014,.0031],'a52b2d',1,n=26,m=17)

def build_own(role):
 d=D[role];M=NativeMesh();P,F,j,morphs=read_body(d)
 cut=j['joint-neck'][2]+d['height']*.005
 p,f,bids,a,ctr=clip_body(P,F,cut)
 crown=d['height'];z0=max(cut+.006,crown-crown/d['heads'])
 face=Face(d,z0,ctr[1]);face.h=crown-z0
 face.fullhead(M,p,f,bids,a,ctr);face.features(M);own_hair(face,M)
 meta=makecloth(M,d,p,f,j);M.join();assert np.isfinite(M.p).all()
 return M,d,j,morphs,meta,face
if __name__=='__main__':
 role=sys.argv[1];M,d,j,morphs,meta,face=build_own(role)
 o,rec=write_asset(role,M,d,j,morphs,meta,face);render_sheets(role,M,d,face,o);print(role,rec['counts'],rec['geometrySHA'],flush=True)
