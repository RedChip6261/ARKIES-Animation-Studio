from organic_cast import *
from PIL import ImageDraw,ImageFont
role=sys.argv[1];o=OUT/role
R=json.load(open(o/'native.json'));d=R['design'];q=np.load(o/'native_eval.npz')
M=Mesh();M.p=q['p'];M.t=q['tri'];M.c=q['c']
proof=json.load(open(o/'contact_action_readback.json'));n=1+len(proof)
im=Image.new('RGB',(480*n,850),'#18242C');dr=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',27)
sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
dr.text((16,14),d['label']+' | native action re-opened and contact verified',font=font,fill='white')
dr.text((16,48),'All displayed meshes extracted from evaluated Blender native actions; actual C++ renders',font=sm,fill='#D9C7AE')
states=[(M.p,'NEUTRAL / REST')]+[(np.load(o/t['packet'])['p'],t['action'].replace('Contact-safe ',''))for t in proof]
for i,(p,lab) in enumerate(states):
 target=np.array([0,0,d['height']*.52])
 im.paste(view(M,0,target=target,h=d['height']*1.13,w=480,H=450,dist=3.8,p=p),(i*480,80));im.paste(view(M,-45,target=target,h=d['height']*1.13,w=480,H=260,dist=3.8,p=p),(i*480,530))
 dr.text((i*480+12,798),lab,font=sm,fill='white')
 im.save(o/'contact_actions.jpg',quality=92)
