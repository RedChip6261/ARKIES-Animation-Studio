"""Actual identical source, camera and C++ lighting profile comparison."""
from organic_cast import *
from PIL import ImageDraw,ImageFont
import form,ctypes,pathlib
orig=form.lib
def trial():
 d=ctypes.CDLL(str(pathlib.Path('work/raster_natural_cel_trial.so').resolve())).draw_frame;d.restype=None;d.argtypes=[ctypes.c_int]*4+[ctypes.c_void_p]*5;return d
for role in sys.argv[1:]:
 o=OUT/role;g=np.load(o/'geometry.npz');r=json.load(open(o/'native.json'));d=r['design'];m=NativeMesh();m.p=g['p'];m.c=g['c'];m.t=g['tri'];m.obj=r['sections'];m.poly=r['polygons'];P,F,j,morphs=read_body(d);cut=j['joint-neck'][2]+d['height']*.005;bp,bf,bids,angs,ctr=clip_body(P,F,cut);face=Face(d,r['neck_plane'],ctr[1]);face.h=d['height']-r['neck_plane']
 if role.startswith('tata'):face.z0-=.021;face.cy-=.064
 W,H=450,560;sheet=Image.new('RGB',(W*2,H*2+77),'#19242f');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',21);draw.text((14,10),d['label']+' | same geometry / same camera',font=font,fill='#ffdbad');draw.text((14,42),'Original cel lights',font=font,fill='#ddd');draw.text((W+14,42),'Natural cel light trial',font=font,fill='#ddd')
 for i,a in enumerate([0,42]):
  for j,fun in enumerate([orig,trial]):
   form.lib=fun;img=view(m,a,target=[0,face.cy,face.z0+face.h*.39],h=face.h*1.85,w=W,H=H,s=1,dist=face.h*3.3,bg=1);sheet.paste(img,(j*W,77+i*H))
 sheet.save(o/'natural_cel_comparison.jpg',quality=91,subsampling=0);print(role,r['geometrySHA'],flush=True)
form.lib=orig
