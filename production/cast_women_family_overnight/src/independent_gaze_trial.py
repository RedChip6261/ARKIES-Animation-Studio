"""Experimental actual native curved iris insert surfaces and coordinated
left/right/up/down gaze shape targets, keeping the existing character identity.
Not spherical eyeball IK or photographic/raster replacement. Isolated trial."""
from organic_cast import *
from PIL import ImageDraw,ImageFont
role=sys.argv[1];src=OUT/role;o=OUT/(role+'_gaze_trial');o.mkdir(exist_ok=True);rec=json.load(open(src/'native.json'));d=rec['design'];g=np.load(src/'geometry.npz');P=g['p'].copy();C=g['c'].copy();T=g['tri'].copy();D0=np.load(src/'expression_targets.npz');deltas={k:D0[k].copy()for k in D0.files};F=rec['polygons'];s=rec['sections'];n0=len(P);newP=[];newC=[];newF=[];newT=[];newS=[];newD={key:[]for key in list(deltas)+['gaze_left','gaze_right','gaze_up','gaze_down']};allkeys=list(newD)
for side in [-1,1]:
 name,start,n,*_=next(i for i in s if i[0]==f'Face • eye, lids, brow {side}');q=P[start:start+31*84].reshape(31,84,3).copy();# x ordering sign-aware
 xvals=q[0,:,0]*side;lower=q[0,:,2];upper=q[-1,:,2];
 # restore a true continuous scleral surface, retaining geometry and shading.
 b=np.linspace(0,1,31)[:,None];white=grad('d7baa3','fff0d9',sm(.94,.31,b)+np.zeros((31,84)));C[start:start+31*84]=white.reshape(-1,3)
 # Project an independent native curved iris disc onto the exact eye surface;
 # upper/lower geometric clipping solved in angular radius, not painted mask.
 theta=wheel(64);u=lin(20)[:,None];base_x=float(np.interp(.56,lin(84),xvals));base_z=float((np.interp(base_x,xvals,lower)+np.interp(base_x,xvals,upper))/2)
 def iris(cx,cz):
  rx=(xvals[-1]-xvals[0])*.265;rz=rx*.95;limits=[]
  for a in theta:
   hi=1.0
   for _ in range(14):
    t=hi;xx=cx+rx*cos(a)*t;zz=cz+rz*sin(a)*t;loz=np.interp(xx,xvals,lower);hiz=np.interp(xx,xvals,upper)
    if xx>xvals[0]+.0002 and xx<xvals[-1]-.0002 and zz>loz+.00025 and zz<hiz-.00025:break
    hi*=.88
   limits.append(hi)
  rr=u*np.asarray(limits)[None];xx=cx+rx*cos(theta)[None]*rr;zz=cz+rz*sin(theta)[None]*rr
  col=np.interp(xx.ravel(),xvals,np.arange(84));i0=np.minimum(col.astype(int),82);tu=col-i0;lz=np.interp(xx.ravel(),xvals,lower);hz=np.interp(xx.ravel(),xvals,upper);bb=np.clip((zz.ravel()-lz)/np.maximum(.0001,hz-lz),0,1)*30;j0=np.minimum(bb.astype(int),29);tv=bb-j0
  yy=(q[j0,i0,1]*(1-tu)+q[j0,i0+1,1]*tu)*(1-tv)+(q[j0+1,i0,1]*(1-tu)+q[j0+1,i0+1,1]*tu)*tv
  yy=yy.reshape(xx.shape)-.0012-.0016*(1-rr**2)
  return v(side*xx,yy,zz),rr,xx,zz
 # Avoid degenerate center rings: replace radial row 0 with one apex vertex.
 rest,rr,xx,zz=iris(base_x,base_z);restflat=np.vstack([rest[1:].reshape(-1,3),rest[0,0]]).astype('f');C0=grad('3b281f','99552e',sm(.75,.18,rr)+0*rr);C0=grad(C0,'261e21',sm(.52,.41,rr));C0=grad(C0,'302021',sm(.84,.96,rr));glint=np.hypot((xx-base_x+.0027),(zz-base_z-.0030));C0=grad(C0,'fff8ed',sm(.00175,.00085,glint));cf=np.vstack([C0[1:].reshape(-1,3),C0[0,0]]).astype('f')
 ff=[];N=64;nr=19;ap=nr*N
 for j in range(N):ff.append([ap,j,(j+1)%N])
 for i in range(nr-1):
  for j in range(N):ff.append([i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j])
 # Actual coordinated gaze targets on both eye surfaces, same local world gaze.
 for key in allkeys:
  if key.startswith('gaze_'):
   dx={'gaze_left':-.0034,'gaze_right':.0034,'gaze_up':0.,'gaze_down':0.}[key]*side;dz={'gaze_left':0.,'gaze_right':0.,'gaze_up':.0017,'gaze_down':-.0015}[key];r2,_,__,___=iris(base_x+dx,base_z+dz);target=np.vstack([r2[1:].reshape(-1,3),r2[0,0]]).astype('f');dd=target-restflat
  elif key=='blink':dd=np.zeros_like(restflat);dd[:,1]=.010;dd[:,2]=(base_z-restflat[:,2])*.92
  else:
   # Existing expression targets move the surrounding face and eye surface.
   # Local nearest actual patch target warp keeps separate insert aligned.
   old=D0[key][start:start+31*84];tree=cKDTree(q.reshape(-1,3)[:,[0,2]]);dst,ix=tree.query(restflat[:,[0,2]],k=4);ww=1/(.0005+dst)**2;dd=(old[ix]*ww[:,:,None]).sum(1)/ww.sum(1)[:,None]
  newD[key].append(dd.astype('f'))
 ofs=n0+sum(len(x)for x in newP);to=len(T)+sum(len(x)for x in newT);tri=np.array([[face[0],face[j],face[j+1]]for face in ff for j in range(1,len(face)-1)],'i');tr=np.zeros((len(tri),7),'i');tr[:,:3]=tri+ofs;tr[:,3]=3;newP.append(restflat);newC.append(cf);newF.extend([[x+ofs for x in face]for face in ff]);newT.append(tr);newS.append([f'Face • independent curved iris {side}',ofs,len(restflat),to,len(tr),'head'])
P=np.vstack([P,*newP]).astype('f');C=np.vstack([C,*newC]).astype('f');T=np.vstack([T,*newT]).astype('i');F.extend(newF);s.extend(newS);rec['role']=role+'_gaze_trial';rec['counts']={'vertices':len(P),'triangles':len(T),'nativePolygons':len(F),'quads':sum(len(f)==4 for f in F)};rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);json.dump(rec,open(o/'native.json','w'),indent=1);outD={k:np.vstack([deltas.get(k,np.zeros((n0,3),'f')),*newD[k]]).astype('f')for k in allkeys};np.savez_compressed(o/'expression_targets.npz',**outD);qa={'role':role+'_gaze_trial','base_geometry_sha':rec['geometrySHA'],'static_only':True,'targets':{k:{'changed_vertices':int((np.linalg.norm(x,axis=1)>1e-6).sum()),'max_deformation_m':float(np.linalg.norm(x,axis=1).max())}for k,x in outD.items()},'scope':'Actual separate curved iris insert and coordinated gaze shape geometry. No full spherical eyeball or animated eye contact approval.'};json.dump(qa,open(o/'expression_QA.json','w'),indent=2)
# Same actual face and camera for every eye direction.
m=NativeMesh();m.p=P;m.c=C;m.t=T;m.obj=s;m.poly=F;hh=d['height']-rec['neck_plane'];cy=float(P[:rec['sections'][0][2],1].min())*.3;W,H=400,440;im=Image.new('RGB',(5*W,H+85),'#1b2630');draw=ImageDraw.Draw(im);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15);draw.text((16,14),d['label'].upper()+' • INDEPENDENT CURVED IRIS GAZE EXPERIMENT',font=ft,fill='#ffdbb1');draw.text((16,51),'Actual geometry and same native identity • no dynamic eye-motion approval',font=small,fill='white')
for i,key in enumerate(['neutral','gaze_left','gaze_right','gaze_up','gaze_down']):
 q=P if key=='neutral'else P+outD[key];img=view(m,0,target=[0,cy,rec['neck_plane']+hh*.50],h=hh*1.28,w=W,H=H,s=1,dist=hh*3,bg=1,p=np.ascontiguousarray(q,dtype='f'));im.paste(img,(i*W,75));draw.text((i*W+12,H+61),key.upper(),font=small,fill='white')
im.save(o/'gaze_sheet.jpg',quality=94);print(qa,flush=True)
