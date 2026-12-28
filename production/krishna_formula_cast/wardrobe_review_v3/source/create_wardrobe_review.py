import pathlib,json,io
from PIL import Image,ImageDraw,ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
D=pathlib.Path('.');out=pathlib.Path('/workspace/scratch/06e52428a14f/wardrobe_delivery');out.mkdir(exist_ok=True);M=json.load(open('wardrobe_selected_manifest.json'));rows=M['roles'];female=['lakshmi','ila','family_a','family_c','mother','sister','vishakha']
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=lambda n:ImageFont.truetype(fontpath,n)
notes={'lakshmi':'Old sari border, face, hair and body unchanged. Rear cloth variant still requires artist and motion review.','ila':'Actual rear pallu fitted against native skirt; waist transition remains visibly stiff.','family_a':'Actual torso-fit sari; rear pallu revised, arm-lowering rejected due contact.','family_c':'Actual torso-fit sari; rear pallu revised, only small arm adjustment tested.','mother':'Original palette, actual smooth sari and rear drape, source body retained.','sister':'Original palette, actual smooth sari and rear drape, no safe relaxed-pose candidate.','vishakha':'Wrong skirt replaced by own bifurcated trousers; three curved chest bands plus shoulder pieces.','family_b':'Wrong skirt replaced by own native cream trousers and brown tunic, source palette.','family_d':'Wrong skirt replaced by own native tan trousers and green tunic, source palette.','guard':'Wrong placket replaced by source curved gold chest and shoulder panels.','chinni':'Original source-sheet stature corrected; not a human wardrobe revision.'}
def img(p,size):
 x=Image.open(p).convert('RGB');x.thumbnail(size,Image.Resampling.LANCZOS);return x
def paste(im,p,box):
 x=img(p,(box[2]-box[0],box[3]-box[1]));im.paste(x,(box[0]+(box[2]-box[0]-x.width)//2,box[1]+(box[3]-box[1]-x.height)//2))
def crop_source(role,p):
 x=Image.open(p).convert('RGB')
 if 'families' in p.name:return x
 return x.crop((15,75,655,480))
def build(row):
 role=row['role'];im=Image.new('RGB',(1200,1120),(24,26,34));d=ImageDraw.Draw(im);d.text((25,18),role.upper()+' | ORIGINAL SHEET VS ACTUAL REVISED NATIVE',font=f(27),fill=(252,223,164));d.text((25,56),'REVIEW ONLY • not approved or Krishna-parity • no animation clearance',font=f(17),fill=(231,217,188))
 ref=D/'original_sheets'/pathlib.Path(row['reference']['reference_path']).name.replace('.svg','.png');sx=crop_source(role,ref);sx.thumbnail((1150,310),Image.Resampling.LANCZOS);im.paste(sx,((1200-sx.width)//2,82));d.text((25,400),'ORIGINAL ROLE SHEET (existing WIP concept; not final model)',font=f(19),fill=(248,219,161))
 d.text((25,434),'BEFORE — previous V2 native (rejected)',font=f(19),fill=(243,214,154));d.text((625,434),'AFTER — actual V3 revised native',font=f(19),fill=(243,214,154))
 for k,angle in enumerate((0,38,90)):
  p0=D/'eye_results'/f'{role}_{angle}_body.jpg';p1=D/'wardrobe_selected_results'/f'{role}_{angle}_body.jpg'
  if role=='lakshmi'and angle in (0,90):
   p0=D/'wardrobe_v7_results'/f'lakshmi_actual_native_before_{angle}.jpg';p1=D/'wardrobe_v7_results'/f'lakshmi_actual_native_after_{angle}.jpg'
  if not p0.exists():p0=D/'results'/f'{role}_{angle}_body.jpg'
  for p,x in [(p0,25+k*190),(p1,625+k*190)]:
   if p.exists():paste(im,p,(x,463,x+180,865))
 d.text((25,881),notes.get(role,'Actual independent source garment deformation; exact identity not replaced. Static scoped contact gate only.'),font=f(16),fill=(242,218,176));d.text((25,918),'All artistic approvals remain pending. Full anatomy, natural folds, hands and motion must be checked against role sheet.',font=f(16),fill=(238,207,162))
 d.text((25,956),'Native source SHA256: '+row['native_sha256'][:24]+'…  |  Exact reference: '+row['reference']['reference_sha256'][:20]+'…',font=f(16),fill=(183,189,201))
 return im.crop((0,0,1200,1000))
def pdf(name,roles):
 c=canvas.Canvas(str(out/name),pagesize=(900,750),pageCompression=1)
 for r in roles:
  im=build(r);b=io.BytesIO();im.save(b,format='JPEG',quality=78,optimize=True);b.seek(0);c.drawImage(ImageReader(b),0,0,900,750);c.showPage()
 c.save()
ordered=sorted(rows,key=lambda r:(female.index(r['role']) if r['role'] in female else 99,r['role']))
pdf('ARKIES_Wardrobe_V3_All_Character_Comparisons.pdf',ordered)
pdf('ARKIES_Ladies_Wardrobe_V3_Source_Comparison.pdf',[r for r in ordered if r['role'] in female])
# mobile proof mosaic of actual comparisons only, focus full body and profile
im=Image.new('RGB',(1400,1900),(25,26,34));d=ImageDraw.Draw(im);d.text((20,12),'WOMEN | Original role-specific native garment correction',font=f(30),fill=(246,220,161));d.text((20,54),'Before / after actual models • review only • no approval or animation claim',font=f(20),fill=(230,218,188))
for i,role in enumerate(female):
 x=20+(i%4)*345;y=100+(i//4)*875;d.text((x,y),role.upper(),font=f(22),fill=(245,221,165))
 for j,angle in enumerate((0,90)):
  for s,folder in enumerate(('eye_results','wardrobe_selected_results')):
   p=D/folder/f'{role}_{angle}_body.jpg'
   if role=='lakshmi':p=D/'wardrobe_v7_results'/f'lakshmi_actual_native_{"before" if s==0 else "after"}_{angle}.jpg'
   if not p.exists():p=D/'results'/f'{role}_{angle}_body.jpg'
   if p.exists():paste(im,p,(x+s*165,y+40+j*400,x+s*165+155,y+40+j*400+375))
 d.text((x+20,y+815),'BEFORE             AFTER',font=f(15),fill=(236,216,181))
im.save(out/'ARKIES_Ladies_V3_before_after.jpg',quality=88,optimize=True)
print('done')
