"""Actual C++ face target render from exact stored native deformation packet."""
from organic_cast import *
from wardrobe_v11 import SeniorFace
from PIL import ImageDraw,ImageFont
role=sys.argv[1];o=OUT/role;g=np.load(o/'geometry.npz');rec=json.load(open(o/'native.json'));d=rec['design'];p=g['p'].copy();m=NativeMesh();m.p=p;m.c=g['c'];m.t=g['tri'];m.obj=rec['sections'];m.poly=rec['polygons'];P,F,j,morphs=read_body(d);cut=j['joint-neck'][2]+d['height']*.005;bp,bf,bids,aa,ctr=clip_body(P,F,cut);f=(SeniorFace if d['stage']=='elder' else Face)(d,rec['neck_plane'],ctr[1]);f.h=d['height']-rec['neck_plane']
if d['stage']=='child':f.w*=1.23;f.dep*=1.18
if role.startswith('tata'):f.z0-=.021;f.cy-=.064
deltas=dict(np.load(o/'expression_targets.npz'));W,H=360,410;sheet=Image.new('RGB',(5*W,H+90),'#1b2630');draw=ImageDraw.Draw(sheet);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
draw.text((22,15),d['label'].upper()+' • FACIAL PERFORMANCE DESIGN CANDIDATES',font=ft,fill='#ffdbb1');draw.text((22,50),'Actual exact stored vertex shape targets • same character/camera • review only',font=small,fill='#d7dfe0')
for i,k in enumerate(['neutral']+list(deltas)):
 q=p if k=='neutral'else p+deltas[k];img=view(m,6,target=[0,f.cy,f.z0+f.h*.49],h=f.h*1.35,w=W,H=H,s=1,dist=f.h*3,bg=1,p=np.ascontiguousarray(q,dtype='f'));sheet.paste(img,(i*W,81));draw.text((i*W+12,H+68),k.replace('_',' ').upper(),font=small,fill='white')
sheet.save(o/'expression_sheet.jpg',quality=94,subsampling=0);print(role,rec['geometrySHA'],flush=True)
