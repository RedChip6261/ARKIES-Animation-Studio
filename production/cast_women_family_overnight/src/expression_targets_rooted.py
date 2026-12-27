"""Create editable per-character facial shape targets from exact source surfaces.
Static expression design proof, not Telugu phoneme/lip-sync acceptance.
"""
from organic_cast import *
from wardrobe_v11 import SeniorFace
from PIL import Image,ImageDraw,ImageFont
role=sys.argv[1];o=OUT/role;g=np.load(o/'geometry.npz');rec=json.load(open(o/'native.json'));d=rec['design'];p=g['p'].copy();m=NativeMesh();m.p=p;m.c=g['c'];m.t=g['tri'];m.obj=rec['sections'];m.poly=rec['polygons']
P,F,j,morphs=read_body(d);cut=j['joint-neck'][2]+d['height']*.005;bp,bf,bids,angles,ctr=clip_body(P,F,cut)
f=(SeniorFace if d['stage']=='elder' else Face)(d,rec['neck_plane'],ctr[1]);f.h=d['height']-rec['neck_plane'];
if d['stage']=='child':f.w*=1.23;f.dep*=1.18
if role=='tata':f.z0-=.021;f.cy-=.064
# Which vertices are actual connected frontal skin vs explicit facial inserts.
active=np.zeros(len(p),bool);eyemask=np.zeros(len(p),bool);eye_visible_surface=np.zeros(len(p),bool);faceinsert=np.zeros(len(p),bool)
for name,start,n,*_ in rec['sections']:
 if 'integrated CC0 body' in name:active[start:start+n]=True
 elif name.startswith('Face •') and (not any(x in name for x in ['ear','hair','stubble','beard']) or any(x in name for x in ['stubble','beard','moustache fibers'])):
  active[start:start+n]=True;faceinsert[start:start+n]=True;eyemask[start:start+n]='eye, lids, brow' in name
  if 'eye, lids, brow' in name:eye_visible_surface[start:start+31*84]=True
x=p[:,0].astype(float);z=(p[:,2]-f.z0)/f.h;y=p[:,1]
front=sm(f.cy+.003,f.cy-.019,y)*sm(.035,.14,z)*sm(.80,.69,z)*active
masks={};deltas={}
for key in ['warm_smile','concern','quiet_resolve','blink']:
 dx=np.zeros(len(p),float);dz=np.zeros(len(p),float)
 ax=abs(x);mouth=ga(z,.219,.050)*ga(ax,f.w*.27,.016);mouth_inner=ga(z,.218,.041)*ga(x,0,.044)
 cheek=ga(z,.340,.11)*ga(ax,f.w*.53,.020)
 brow=ga(z,.575,.055)*ga(ax,f.w*.46,.025);innerbrow=ga(z,.566,.055)*ga(ax,f.w*.23,.018);outerbrow=ga(z,.573,.055)*ga(ax,f.w*.63,.018)
 eye=ga(z,.485,.050)*ga(ax,f.w*.46,.025)
 if key=='warm_smile':
  dz=.0062*mouth+.0024*cheek;dx=np.sign(x)*.0023*mouth_inner
 elif key=='concern':
  dz=-.0043*mouth+.0050*innerbrow-.0029*outerbrow-.0012*eye;dx=-np.sign(x)*.0011*mouth_inner
 elif key=='quiet_resolve':
  dz=-.0041*innerbrow+.0006*outerbrow-.0017*mouth-.0012*eye;dx=-np.sign(x)*.0015*mouth_inner
 elif key=='blink':
  # compress only the eye/lid insert region around each natural eye ridge;
  # not a viseme or production blink claim until animated/visible validation.
  mid=.478 if d['stage']=='elder' else .485
  mask=sm(mid-.070,mid-.047,z)*sm(mid+.070,mid+.043,z)*eyemask*ga(ax,f.w*.46,.038)
  dz=(mid-z)*f.h*.94*mask
 dx*=front;dz*=front
 newx=x+dx;newz=z+dz/f.h
 # Project each facial surface through the underlying organic face field to
 # preserve skin/feature alignment when the facial shape changes.
 dy=np.zeros(len(p));ids=np.flatnonzero((abs(dx)+abs(dz))>1e-8)
 dy[ids]=f.front(x[ids],z[ids])-f.front(newx[ids],newz[ids])
 # Explicit exposed eye insertion surface is occluded behind closed lid skin in
 # this static target. Not a full production orbital eyeball/lid simulation.
 if key=='blink':dy[eye_visible_surface]+=.0085
 delta=np.column_stack([dx,dy,dz]).astype('f');deltas[key]=delta
 np.savez_compressed(o/'expression_targets.npz',**deltas)
W,H=360,410;sheet=Image.new('RGB',(5*W,H+90),'#1b2630');draw=ImageDraw.Draw(sheet);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
draw.text((22,15),d['label'].upper()+' • FACIAL PERFORMANCE DESIGN CANDIDATES',font=ft,fill='#ffdbb1');draw.text((22,50),'Actual native vertex shape targets, same identity and camera • no dynamic approval',font=small,fill='#d7dfe0')
for i,key in enumerate(['neutral']+list(deltas)):
 q=p if key=='neutral' else p+deltas[key];img=view(m,6,target=[0,f.cy,f.z0+f.h*.49],h=f.h*1.35,w=W,H=H,s=1,dist=f.h*3,bg=1,p=np.ascontiguousarray(q,dtype='f'));sheet.paste(img,(i*W,81));draw.text((i*W+12,H+68),key.replace('_',' ').upper(),font=small,fill='white')
sheet.save(o/'expression_sheet.jpg',quality=94,subsampling=0)
rep={'role':role,'base_geometry_sha':rec['geometrySHA'],'static_only':True,'targets':{key:{'changed_vertices':int((np.linalg.norm(q,axis=1)>1e-6).sum()),'max_deformation_m':float(np.linalg.norm(q,axis=1).max())}for key,q in deltas.items()},'scope':'Verified shapes authored from exact face, not phoneme mapping or motion approval.'};json.dump(rep,open(o/'expression_QA.json','w'),indent=2);print(rep,flush=True)
