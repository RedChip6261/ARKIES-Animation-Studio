from organic_cast import *
from PIL import ImageDraw,ImageFont
role=sys.argv[1];o=OUT/role;r=json.load(open(o/'native.json'));d=r['design'];q=np.load(o/'native_eval.npz');qa=json.load(open(o/'expression_qa.json'))
M=Mesh();M.p=q['p'];M.t=q['tri'];M.c=q['c']
w=400;H=515;out=Image.new('RGB',(w*5,H+110),'#1b2630');dr=ImageDraw.Draw(out)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',27);sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
dr.text((18,17),d['label']+' | native visual facial-expression studies',font=font,fill='white')
dr.text((18,54),'Original head topology and actual evaluated Blender shape keys. Not full lip-sync controls.',font=sm,fill='#E4C79F')
z0=r['neck_plane'];h=d['height']-z0;target=[0,r['joints']['joint-neck'][1]-.010,z0+.53*h]
states=[(M.p,'NEUTRAL')]+[(np.load(o/t['packet'])['p'],t['expression'].upper())for t in qa['tests']]
for i,(p,label) in enumerate(states):
 out.paste(view(M,0,target=target,h=h*1.37,w=w,H=H,dist=.85,bg=1,p=p),(i*w,80))
 dr.text((i*w+13,H+85),label,font=sm,fill='white')
out.save(o/'expression_views.jpg',quality=94)
