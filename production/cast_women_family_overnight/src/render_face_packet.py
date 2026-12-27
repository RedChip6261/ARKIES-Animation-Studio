"""Exact source facial turnarounds with accurate actual head center and
expanded vertical frame, so profile and neck aren't hidden/cropped."""
from organic_cast import *
from PIL import ImageDraw,ImageFont
role=sys.argv[1];o=OUT/role;g=np.load(o/'geometry.npz');r=json.load(open(o/'native.json'));d=r['design'];m=NativeMesh();m.p=g['p'];m.c=g['c'];m.t=g['tri'];m.obj=r['sections'];m.poly=r['polygons'];P,F,j,morphs=read_body(d);cut=j['joint-neck'][2]+d['height']*.005;bp,bf,bids,angs,ctr=clip_body(P,F,cut);face=Face(d,r['neck_plane'],ctr[1]);face.h=d['height']-r['neck_plane'];
if role.startswith('tata'):face.z0-=.021;face.cy-=.064
W,H=720,800;sheet=Image.new('RGB',(W*2,H+85),'#1b2630');draw=ImageDraw.Draw(sheet);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',31);smf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18);draw.text((20,18),d['label']+' • facial anatomy close-up',font=ft,fill='#ffdbb1');draw.text((20,52),'Accurate same-model head center • front and three-quarter • review only',font=smf,fill='#cbd5d7')
for i,a in enumerate([0,42]):
 viewtarget=[0,face.cy,face.z0+face.h*.39];img=view(m,a,target=viewtarget,h=face.h*1.85,w=W,H=H,s=1,dist=face.h*3.3,bg=1);sheet.paste(img,(i*W,85))
sheet.save(o/'face_views.jpg',quality=95,subsampling=0);print(role,r['geometrySHA'],flush=True)
