"""Actual independent simian facial expression targets on the corrected
Chinni native sculpt; geometric eyelid closure and cheek/muzzle motions.
Not a human facial source or lip-sync acceptance."""
from chinni_v5 import NativeMonkeyFace
from organic_cast import *
from PIL import Image,ImageDraw,ImageFont
role='chinni';o=OUT/role;g=np.load(o/'geometry.npz');rec=json.load(open(o/'native.json'));d=rec['design'];p=g['p'];m=NativeMesh();m.p=p;m.t=g['tri'];m.c=g['c'];m.obj=rec['sections'];m.poly=rec['polygons'];raw=np.load(ROOT/'work/chinni_body_quad_repaired.npz')['p'];off=float(raw[:,2].min());z0=.222-off;face=NativeMonkeyFace(d,z0,-.003,p[:len(raw)],json.load(open(ROOT/'work/chinni_body_faces.json')))
x=p[:,0].astype(float);z=(p[:,2]-z0)/face.h;y=p[:,1];active=np.zeros(len(p),bool);eye=np.zeros(len(p),bool);iris=np.zeros(len(p),bool);lids=np.zeros(len(p),bool)
for name,start,n,*_ in rec['sections']:
 if any(k in name for k in ['continuous organic remeshed','huge glossy eye','rounded macaque nose']):active[start:start+n]=True
 if 'huge glossy eye' in name:eye[start:start+n]=True;iris[start:start+43*84]=True;lids[start+43*84:start+43*84+7*84+2*84*8]=True
front=sm(face.cy+.003,face.cy-.018,y)*sm(.02,.10,z)*sm(.90,.79,z)*active;deltas={}
for key in ['playful_smile','curious_alert','concern','blink']:
 ax=abs(x);mouth=ga(z,.197,.070)*ga(ax,.021,.011);cheek=ga(z,.30,.13)*ga(ax,.034,.017);brow=ga(z,.62,.070)*ga(ax,.025,.021);eye_m=ga(z,.49,.08)*ga(ax,.027,.020);dx=np.zeros(len(p));dz=np.zeros(len(p))
 if key=='playful_smile':dz=.0048*mouth+.0020*cheek;dx=np.sign(x)*.0016*mouth
 elif key=='curious_alert':dz=.0042*brow+.0019*eye_m
 elif key=='concern':dz=-.0032*mouth+.0038*brow-.0011*eye_m
 elif key=='blink':mask=sm(.385,.421,z)*sm(.595,.558,z)*eye*ga(ax,.027,.034);dz=(.49-z)*face.h*.94*mask
 dx*=front;dz*=front;ids=np.flatnonzero(abs(dx)+abs(dz)>1e-7);dy=np.zeros(len(p))
 # Exact underlying native triangle support preserves face-relative depth
 # during the actual geometric cheek and mouth movement.
 if len(ids):
  old=face.point(x[ids],z[ids],0)[:,1];new=face.point(x[ids]+dx[ids],z[ids]+dz[ids]/face.h,0)[:,1];dy[ids]=np.clip(new-old,-.0035,.0035)
 if key=='blink':
  # Closed eyelid is evaluated explicitly on the native scalp/muzzle ray
  # surface. Previous Gaussian squeeze left triangular exposed iris patches.
  # Occlude the iris surface well behind skin; form the actual lid/rail line
  # on its exact curved closed location, leaving brows unchanged.
  close=iris|lids;zclosed=.49+(z[close]-.49)*.045;dz[close]=(zclosed-z[close])*face.h;dx[close]=0
  lidnew=face.point(x[lids],.49+(z[lids]-.49)*.045,.0016)[:,1];dy[lids]=lidnew-y[lids]
  irnew=face.point(x[iris],.49+(z[iris]-.49)*.025,-.018)[:,1];dy[iris]=irnew-y[iris]
  # Move each actual eyelash/lower-lid tube ring rigidly to a closed curved
  # centerline. Keeping ring thickness prevents dotted z-fighting or a
  # disappearing line when the iris becomes fully occluded.
  for nm,st,nn,*_ in rec['sections']:
   if 'huge glossy eye' not in nm:continue
   for start2,sgn in [(st+43*84+7*84,-1),(st+43*84+7*84+84*8,1)]:
    ids2=np.arange(start2,start2+84*8).reshape(84,8);qq=p[ids2];center=qq.mean(1);t=lin(84);zz=.49+sgn*.009*sin(pi*t);target=face.point(center[:,0],zz,.0020 if sgn<0 else .0034);dv=target-center;dx[ids2.ravel()]=np.repeat(dv[:,0],8);dy[ids2.ravel()]=np.repeat(dv[:,1],8);dz[ids2.ravel()]=np.repeat(dv[:,2],8)
 deltas[key]=np.column_stack([dx,dy,dz]).astype('f')
np.savez_compressed(o/'expression_targets.npz',**deltas);rep={'role':role,'base_geometry_sha':rec['geometrySHA'],'static_only':True,'targets':{k:{'changed_vertices':int((np.linalg.norm(v,axis=1)>1e-6).sum()),'max_deformation_m':float(np.linalg.norm(v,axis=1).max())}for k,v in deltas.items()},'scope':'Actual simian facial target geometry, neutral+smile/alert/concern/blink; no full facial animation or user approval.'};json.dump(rep,open(o/'expression_QA.json','w'),indent=2)
W,H=390,430;sheet=Image.new('RGB',(5*W,H+85),'#1b2630');draw=ImageDraw.Draw(sheet);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);draw.text((18,12),'CHINNI • INDEPENDENT SIMIAN FACIAL PERFORMANCE',font=ft,fill='#ffdbb1');draw.text((18,50),'Actual native animal source shape targets • review-only',font=small,fill='white')
for i,k in enumerate(['neutral']+list(deltas)):
 q=p if k=='neutral' else p+deltas[k];im=view(m,6,target=[0,face.cy,z0+face.h*.49],h=face.h*1.68,w=W,H=H,s=1,dist=face.h*3.8,bg=1,p=np.ascontiguousarray(q,dtype='f'));sheet.paste(im,(i*W,75));draw.text((i*W+10,H+61),k.replace('_',' ').upper(),font=small,fill='white')
sheet.save(o/'expression_sheet.jpg',quality=94);print(rep,flush=True)
