"""Role-specific acting portrait and exact anatomical hand check from the same
selected native packet. No painted sprite or alternate face identity."""
from organic_cast import *
from wardrobe_v11 import SeniorFace
from PIL import ImageDraw,ImageFont
role=sys.argv[1];o=OUT/role;r=json.load(open(o/'native.json'));d=r['design'];g=np.load(o/'geometry.npz');m=NativeMesh();m.p=g['p'];m.c=g['c'];m.t=g['tri'];m.obj=r['sections'];m.poly=r['polygons'];font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';small='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
# Individually chosen acting expression, not generic fixed character pose.
choices={'ila':('quiet_resolve',.8),'tata':('warm_smile',.62),'elder':('quiet_resolve',.67),'mother':('concern',.72),'sister':('concern',.65),'vishakha':('quiet_resolve',.92),'healer':('warm_smile',.62),'family_a':('warm_smile',.58),'family_b':('quiet_resolve',.38),'family_c':('warm_smile',.70),'family_d':('warm_smile',.87)}
expression,weight=choices.get(role,('warm_smile',.6));D=np.load(o/'expression_targets.npz');q=m.p+D[expression]*weight
P,F,j,morphs=read_body(d);cut=j['joint-neck'][2]+d['height']*.005;bp,bf,bids,angles,ctr=clip_body(P,F,cut);f=(SeniorFace if d['stage']=='elder' else Face)(d,r['neck_plane'],ctr[1]);f.h=d['height']-r['neck_plane'];
if role=='tata':f.z0-=.021;f.cy-=.064
# Genuine portrait actual selected geometry + linked source expression target.
W,H=560,620;portrait=Image.new('RGB',(2*W,H+100),'#1b2630');draw=ImageDraw.Draw(portrait);ft=ImageFont.truetype(font,25);smf=ImageFont.truetype(small,15)
draw.text((20,14),d['label'].upper()+' • ROLE-SPECIFIC ACTING PORTRAIT',font=ft,fill='#ffdbb1');draw.text((20,54),expression.replace('_',' ')+' • actual native shape target • review-only',font=smf,fill='#d5dddd')
for i,angle in enumerate([-12,38]):
 im=view(m,angle,target=[0,f.cy,f.z0+f.h*.31],h=f.h*1.80,w=W,H=H,s=1,dist=f.h*3.4,bg=1,p=np.ascontiguousarray(q,dtype='f'));portrait.paste(im,(i*W,81))
portrait.save(o/'acting_portrait.jpg',quality=93,subsampling=0)
# Human fingers are real connected CC0 mesh: both palms and wrist shape shown
# from front and a second angle, including bangle and forearm transition.
W,H=480,510;hands=Image.new('RGB',(4*W,H+90),'#1b2630');draw=ImageDraw.Draw(hands);draw.text((20,14),d['label'].upper()+' • ACTUAL NATIVE HAND ANATOMY',font=ft,fill='#ffdbb1');draw.text((20,55),'Both wrists and palms • four genuine camera views • no pose approval claim',font=smf,fill='#d5dddd')
for i,side in enumerate(['l','r']):
 wr=np.array(r['joints']['joint-'+side+'-hand']);el=np.array(r['joints']['joint-'+side+'-elbow']);tip=np.array(r['joints']['joint-'+side+'-finger-3-4']);target=(wr+tip)*.5+(el-wr)*.06;h=max(.19,np.linalg.norm(tip-wr)*1.9)
 for j,angle in enumerate(([0,-68] if side=='l' else [0,68])):
  im=view(m,angle,target=target,h=h,w=W,H=H,s=1,dist=h*3.4,bg=1);idx=i*2+j;hands.paste(im,(idx*W,81));draw.text((idx*W+14,H+65),side.upper()+' WRIST / '+('FRONT'if j==0 else 'SIDE'),font=smf,fill='white')
hands.save(o/'hand_detail_sheet.jpg',quality=93,subsampling=0)
print(role,'actual role portrait and hand sheet',r['geometrySHA'],flush=True)
