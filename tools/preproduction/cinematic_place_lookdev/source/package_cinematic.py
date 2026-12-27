"""Validate and package only finished cinematic family candidates, never claim approval."""
import pathlib, json, hashlib, zipfile, shutil, csv, math, sys
from PIL import Image,ImageDraw,ImageFont,ImageStat
B=pathlib.Path(__file__).resolve().parents[1];F=B/'families';D=B/'delivery';D.mkdir(exist_ok=True);P=D/'family_archives';P.mkdir(exist_ok=True);N=D/'native_archives';N.mkdir(exist_ok=True)
M=B.parent/'places_recovery/generated/metadata'
renderer=hashlib.sha256((B/'source/render_family.py').read_bytes()).hexdigest()
exact={}
for p in M.glob('*_Place.json'):
 d=json.loads(p.read_text());exact[d['place_sheet_id']]=d
families=sorted({d['layout_family'] for d in exact.values() if not d.get('native_source')})
assert len(families)==70
rows=[];missing=[]
for fam in families:
 r=F/fam
 if not all((r/k).exists() for k in ('Hero.png','Family.blend','ThreeMesh.json','QA.json')):
  missing.append(fam);continue
 qa=json.loads((r/'QA.json').read_text());pic=r/'Hero.png'
 if qa.get('renderer_sha256')!=renderer or qa['actual_render_sha256']!=hashlib.sha256(pic.read_bytes()).hexdigest():
  missing.append(fam);continue
 im=Image.open(pic);im.load();im=im.convert('RGB');std=ImageStat.Stat(im).stddev
 assert im.size==(540,334),(fam,im.size)
 assert max(std)>6,(fam,std)
 rs={'family':fam,'source_occurrence':qa['representative_occurrence'],'canonical_location':qa['canonical_location'],'sha256_pixels':hashlib.sha256(im.tobytes()).hexdigest(),'png_sha256':hashlib.sha256(pic.read_bytes()).hexdigest(),'blend_sha256':hashlib.sha256((r/'Family.blend').read_bytes()).hexdigest(),'three_sha256':hashlib.sha256((r/'ThreeMesh.json').read_bytes()).hexdigest(),'renderer_sha256':renderer,'render_seconds':qa['render_seconds'],'vertices':qa['vertices'],'state':'CINEMATIC_FAMILY_CANDIDATE_UNAPPROVED'}
 rows.append(rs)
 print('VERIFIED_FAMILY',fam,rs['render_seconds'])
if missing and '--partial' not in sys.argv:
 print('INCOMPLETE',missing);sys.exit(2)
assert len({r['sha256_pixels'] for r in rows})==len(rows)
B.joinpath('qa/cinematic_family_qa.json').write_text(json.dumps({'finished':len(rows),'expected':70,'missing':missing,'families':rows},indent=2))
with B.joinpath('qa/family_render_index.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# explicit occurrence-to-family design linkage only; no set identity merge or images per storyboard frame.
by={r['family']:r for r in rows}
occ=[]
for k,d in sorted(exact.items()):
 r=by.get(d['layout_family'])
 native=bool(d.get('native_source'))
 occ.append({'occurrence_id':k,'canonical_location':d['canonical_location'],'layout_family':d['layout_family'],'source_occurrence':k if native else r['source_occurrence'] if r else None,'review_candidate_kind':'EXACT_NATIVE_E002_LOOKDEV' if native else 'REUSABLE_FAMILY_CINEMATIC_CANDIDATE' if r else 'PENDING','physical_set_lock':False,'visual_approval':False,'storyboard_allowed':False})
B.joinpath('qa/occurrence_family_candidate_map.json').write_text(json.dumps(occ,ensure_ascii=False,indent=2))
# actual contact sheets and readable preview sheets.
font='/usr/share/fonts/truetype/dejavu/'
F1=ImageFont.truetype(font+'DejaVuSans-Bold.ttf',19);F2=ImageFont.truetype(font+'DejaVuSans.ttf',15);F3=ImageFont.truetype(font+'DejaVuSans-Bold.ttf',28)
def trim(s,w,draw,font):
 while draw.textlength(s,font=font)>w:s=s[:-2]+'…' if s.endswith('…') else s[:-1]+'…'
 return s
def sheet(rs,out,title):
 W=1100;tw=275;th=220;H=76+math.ceil(len(rs)/4)*th
 im=Image.new('RGB',(W,H),'#132027');d=ImageDraw.Draw(im)
 d.text((13,12),title,font=F3,fill='#eadcb9');d.text((13,47),'Actual perspective Blender Cycles/OIDN family stills • all design candidates remain unapproved.',font=F2,fill='#bfced0')
 for i,r in enumerate(rs):
  x=i%4*tw;y=i//4*th+76
  pic=Image.open(F/r['family']/'Hero.png').convert('RGB');pic.thumbnail((tw-12,th-47),Image.Resampling.LANCZOS);im.paste(pic,(x+(tw-pic.width)//2,y))
  d.text((x+6,y+th-43),trim(r['family'].replace('_',' ').title(),tw-12,d,F1),font=F1,fill='#e3c88f')
  d.text((x+6,y+th-20),trim(r['canonical_location'],tw-12,d,F2),font=F2,fill='#e8e6df')
 im.save(out,quality=89,optimize=True)
for i in range(0,len(rows),12):sheet(rows[i:i+12],D/f'ARKIES_Cinematic_Families_{i+1:02d}-{min(i+12,len(rows)):02d}.jpg',f'ARKIES | Cinematic review {i+1}–{min(i+12,len(rows))} / {len(rows)}')
picks=['home','kitchen','village_lane','pond','forest','temple','royal','mountain_road','desert','fortress_gate','garden','lotus_court']
sheet([by[k] for k in picks if k in by],D/'ARKIES_Cinematic_Family_Samples.jpg','ARKIES | Cinematic environment candidates')
# actual native comparison montage retains source angle reference and recommended hero.
refs=B.parent/'places_recovery/native'
native_paths=[('S1 exact source angle',refs/'E002_S1_environment.png'),('S1 source-angle lookdev',B/'native/E002_S1_Lookdev_0.png'),('S1 camera-level lookdev',B/'native/E002_S1_Lookdev_1.png'),
('S2 exact source angle',refs/'E002_S2_environment.png'),('S2 source-angle lookdev',B/'native/E002_S2_Lookdev_0.png'),('S2 improved portrait camera',B/'native/E002_S2_PortraitCamera_VisibilityCandidate.png'),
('S3 exact source angle',refs/'E002_S3_environment.png'),('S3 initial hero lookdev',B/'native/E002_S3_Lookdev_1.png'),('S3 refined brass and fired clay',B/'native/E002_S3_HearthMaterial_v2.png')]
if all(p.exists() for _,p in native_paths):
 tw=360;th=253;out=Image.new('RGB',(tw*3,th*3+75),'#182329');d=ImageDraw.Draw(out);d.text((12,10),'ARKIES Episode 2 | Native environment lookdev',font=F3,fill='#f0d9a7');d.text((12,44),'Original geometry/prop positions locked • three unapproved place candidates • actual Blender images',font=F2,fill='#b7ccd3')
 for i,(label,p) in enumerate(native_paths):
  pic=Image.open(p).convert('RGB');pic.thumbnail((tw-10,th-32));x=i%3*tw;y=i//3*th+75;out.paste(pic,(x+(tw-pic.width)//2,y));d.text((x+6,y+th-26),label,font=F2,fill='#e8ddd0')
 out.save(D/'ARKIES_E002_Native_Cinematic_Comparison.jpg',quality=90,optimize=True)
# family mesh source/actual render archives, split if over 4.7 MiB; no duplicate gallery archives.
def split_archive(p):
 size=p.stat().st_size;sha=hashlib.sha256(p.read_bytes()).hexdigest()
 if size<4.7*1024*1024:return {'file':p.name,'bytes':size,'sha256':sha,'parts':[{'name':p.name,'bytes':size,'sha256':sha}]}
 parts=[]
 with p.open('rb') as f:
  i=1
  while True:
   b=f.read(4*1024*1024)
   if not b:break
   q=p.with_name(p.name+f'.part{i:02d}');q.write_bytes(b);parts.append({'name':q.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()});i+=1
 return {'file':p.name,'bytes':size,'sha256':sha,'parts':parts}
archives=[]
for i in range(0,len(rows),5):
 q=P/f'ARKIES_Family_{i+1:02d}-{min(i+5,len(rows)):02d}.zip'
 with zipfile.ZipFile(q,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for r in rows[i:i+5]:
   fam=r['family'];folder=F/fam
   for n in ('Hero.png','Family.blend','ThreeMesh.json','QA.json'):z.write(folder/n,f'{fam}/{n}')
   z.write(M/(r['source_occurrence']+'_Place.json'),f'{fam}/Exact_place_metadata.json')
 archives.append(split_archive(q))
P.joinpath('FAMILY_ARCHIVES_SHA256.json').write_text(json.dumps(archives,indent=2))
# Full exact native source candidates, with final render and QA. Native source blend bytes compressed in multi-part archives.
native_specs=[
('E002_S1', ['E002_S1_Cinematic_Lookdev_CANDIDATE.blend','E002_S1_Lookdev_0.png','E002_S1_Lookdev_1.png'],['E002_S1_Lookdev_QA.json']),
('E002_S2', ['E002_S2_PortraitCamera_CANDIDATE.blend','E002_S2_Lookdev_0.png','E002_S2_Lookdev_1.png','E002_S2_PortraitCamera_VisibilityCandidate.png'],['E002_S2_Lookdev_QA.json','E002_S2_PortraitCamera_QA.json']),
('E002_S3', ['E002_S3_HearthMaterial_CANDIDATE.blend','E002_S3_Lookdev_0.png','E002_S3_Lookdev_1.png','E002_S3_HearthMaterial_v2.png'],['E002_S3_Lookdev_QA.json','E002_S3_HearthMaterial_QA.json'])]
narc=[]
for key,files,qa in native_specs:
 if not all((B/'native'/f).exists() for f in files) or not all((B/'qa'/f).exists() for f in qa):continue
 q=N/f'ARKIES_Native_{key}_Cinematic_Candidates.zip'
 with zipfile.ZipFile(q,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for f in files:z.write(B/'native'/f,'native/'+f)
  for f in qa:z.write(B/'qa'/f,'qa/'+f)
  z.write(refs/(key+'_environment.png'),'prior_exact_ref.png')
 narc.append(split_archive(q))
N.joinpath('NATIVE_ARCHIVES_SHA256.json').write_text(json.dumps(narc,indent=2))
# Flat geometry paths for actual Three.js runtime check; not a separate published scene format.
meshdir=B/'qa/three_geometry';meshdir.mkdir(exist_ok=True)
for r in rows:shutil.copyfile(F/r['family']/'ThreeMesh.json',meshdir/(r['family']+'.json'))
expected=B/'qa/family_expected.tsv';expected.write_text(''.join(f"family_{r['family']} draft 540 334\n" for r in rows))
pngdir=B/'qa/all_family_png';pngdir.mkdir(exist_ok=True)
for r in rows:shutil.copyfile(F/r['family']/'Hero.png',pngdir/('family_'+r['family']+'.png'))
print('DONE',len(rows),'of 70',len(narc),'native packages; missing',missing)
