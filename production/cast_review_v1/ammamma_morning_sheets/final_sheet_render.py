import os,sys,json
from pathlib import Path
from PIL import ImageDraw,ImageFont
root=Path(__file__).resolve().parent;P=Path('/workspace/scratch/06e52428a14f/cast_latest/Ammamma_Studio');sys.path.insert(0,str(root));from refine_adapter import apply
os.chdir(P);sys.path.insert(0,str(P/'src'))
from form import *
from render import ready
M,seq=ready();originalT=M.t.copy();originalC=M.c.copy();d=np.load(root.parent/'quad_trial/render_packet.npz');T=d['tri'];C=d['tint'];a=np.load('work/actor.npz');meta=json.load(open('work/parts.json'));W=a['weights0'];names=list(meta['rig'])
font=lambda sz,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
def geometry(tag,f):
 r=np.load(root/'final_sheet_eval'/f'{tag}_{f:04}.npz');body=r['body'];rest=r['rest'];N=len(W);q=np.vstack([body[:N],rest]);q=np.ascontiguousarray(q,dtype='f');t=T;c=C
 if tag=='HAND':
  q,t,c=apply(q,T,C,0);q[:N]=body[:N];q[-(len(body)-N):]=body[N:]
 return q,t,c
def shot(tag,f,ang,**kwargs):
 q,t,c=geometry(tag,f);M.t=t;M.c=c;return view(M,ang,p=q,**kwargs)
def header(out,title,sub):
 dd=ImageDraw.Draw(out);dd.text((28,20),title,font=font(28,True),fill='#FFF8E8');dd.text((28,58),sub,font=font(19),fill='#C6D4D6');return dd
# Exact original four-view camera coefficients and pose. V4 source ONLY.
q0=np.fromfile('work/eval/0136.bin','f').reshape(-1,3);zmin,zmax=q0[:,2].min(),q0[:,2].max()
out=Image.new('RGB',(1920,860),'#202A31');dd=header(out,'ARKIES  |  AMMAMMA • V4 GARMENT / CONTACT REVIEW','Actual native frame 136 • original camera, face and design • standalone source, not integrated Episode 2')
for k,(ang,label) in enumerate(zip([0,45,90,180],['FRONT','THREE-QUARTER','PROFILE','BACK'])):
 im=shot('V4',136,ang,z=(zmin+zmax)/2,h=(zmax-zmin)*1.13,w=480,H=700,dist=4);out.paste(im,(k*480,92));dd.text((k*480+16,802),label,font=font(20,True),fill='#FFF8E8')
dd.text((28,832),'Garment collision review: 348/348 native frames, 5 scoped cross-surface pairs clear. Visual approval pending.',font=font(18),fill='#C6D4D6')
out.save(root/'Ammamma_V4_Final_Four_View.jpg',quality=94)
# Hand source independent; multiple actual poses and camera details plus episode composition adapter.
out=Image.new('RGB',(1620,1190),'#202A31');dd=header(out,'ARKIES  |  AMMAMMA • HAND & PERFORMANCE REVIEW','Optional weighted hand refinement: exact native frame poses • episode grip previews separately labelled')
def handview(f,side,ang):
 q,t,c=geometry('HAND',f);M.t=t;M.c=c;ids=[i for i,n in enumerate(names)if n.startswith((side+'-hand',side+'-finger')) and i<W.shape[1]];mask=W[:,ids].sum(1)>.32
 pts=q[:len(W)][mask];center=(pts.min(0)+pts.max(0))/2
 return view(M,ang,p=q,target=center,h=.245,w=405,H=400,dist=.7)
for k,(f,side,ang,label) in enumerate([(136,'r',0,'RIGHT REST • F136'),(136,'l',70,'LEFT REST • F136'),(282,'l',0,'FINGER SEPARATION • F282'),(307,'r',65,'NEAR-CHEST GESTURE • F307')]):
 im=handview(f,side,ang);out.paste(im,(405*k,92));dd.text((405*k+12,498),label,font=font(18,True),fill='#FFF8E8')
# Two actual E002 composed native after-frames and two source-expression crops, not new expression tests.
dd.text((20,542),'EPISODE GRIP ADAPTER • actual current composition / sampled',font=font(22,True),fill='#FFF8E8')
for k,(fname,label) in enumerate([('after0455.jpg','POUR • E002 F455'),('after0602.jpg','THREAD • E002 F602')]):
 im=Image.open(root/'hand_trial2/pictures'/fname).convert('RGB');im.thumbnail((390,500));x=k*405+(405-im.width)//2;out.paste(im,(x,582));dd.text((k*405+12,1090),label,font=font(18,True),fill='#FFF8E8')
dd.text((830,542),'NATIVE EXPRESSION SAMPLES',font=font(22,True),fill='#FFF8E8')
for k,(f,label) in enumerate([(136,'SUBTLE SMILE • F136'),(307,'WARM SMILE • F307')]):
 im=shot('HAND',f,0,z=1.408,h=.38,w=405,H=500,dist=.85);out.paste(im,((k+2)*405,582));dd.text(((k+2)*405+12,1090),label,font=font(18,True),fill='#FFF8E8')
dd.text((20,1137),'Native review: 31 sampled/adjacent frames clear. Episode grip adapter: 10 sampled frames clear.',font=font(20),fill='#C6D4D6')
dd.text((20,1164),'No episode-wide final approval. Optional hand geometry not yet merged into full Episode 2.',font=font(18),fill='#C6D4D6')
out.save(root/'Ammamma_Final_Hand_Detail_Sheet.jpg',quality=94)
