from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys,hashlib
role=sys.argv[1];o=Path(__file__).resolve().parents[1]/'output'/role
r=json.load(open(o/'native.json'));im=Image.new('RGB',(1680,800),'#1b2630');dr=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',27);sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
dr.text((16,16),r['design']['label']+' | direct Blender Workbench four cameras',font=font,fill='white')
dr.text((16,53),'Native asset, standard studio shading; independent cross-render comparison',font=sm,fill='#D8C4A9')
views=[]
for i,label in enumerate(['FRONT','THREE-QUARTER','PROFILE','BACK']):
 p=o/f'native_blender_{i}.png';q=Image.open(p).convert('RGB');assert q.size==(420,700)
 im.paste(q,(i*420,80));dr.text((i*420+12,780),label,font=sm,fill='white')
 views.append({'angle':label,'image_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':q.size})
im.save(o/'native_blender_four_view.jpg',quality=91)
(o/'native_blender_render_qa.json').write_text(json.dumps({'role':role,'renderer':'Blender 4.3.2 Workbench exact saved native model','verified_views':views},indent=2))
