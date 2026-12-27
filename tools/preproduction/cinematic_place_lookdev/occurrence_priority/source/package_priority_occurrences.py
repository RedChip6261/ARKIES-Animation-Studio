"""Verify, package and create complete actual priority occurrence review, no final approval claim."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat
import json,hashlib,zipfile,shutil
B=Path(__file__).resolve().parents[2];P=B/'occurrence_priority';R=P/'renders';D=P/'delivery';S=D/'stills';S.mkdir(parents=True,exist_ok=True);A=D/'archives';A.mkdir(exist_ok=True);M=B.parent/'places_recovery/generated/metadata'
if not M.is_dir():M=B.parent/'place_sheets/generated/metadata'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
keys=['E001_S1','E001_S2','E001_S3','E003_S1','E003_S2','E003_S3','E004_S1','E004_S2','E004_S3','E005_S1'];rs=[];pix=set()
(P/'qa/png').mkdir(exist_ok=True);(P/'qa/three').mkdir(exist_ok=True)
for k in keys:
 r=R/k;q=json.loads((r/'QA.json').read_text());m=M/(k+'_Place.json');d=json.loads(m.read_text());assert q['occurrence_id']==k and q['source_sha256']==sha(m) and q['exact_layout_features']==d['layout']['features']
 i=Image.open(r/'Hero.png').convert('RGB');i.load();assert i.size==(768,480) and max(ImageStat.Stat(i).stddev)>6 and q['actual_render_sha256']==sha(r/'Hero.png')
 h=hashlib.sha256(i.tobytes()).hexdigest();assert h not in pix;pix.add(h)
 mesh=json.loads((r/'ThreeMesh.json').read_text());assert mesh['occurrence']==k
 names={g['group'].split()[0] for g in mesh['meshes'] if g['group'].startswith('P')}
 expected={a['id'] for a in d['layout']['features'] if a['id']!='P01' or d['layout_family'] not in ('village_lane',)}
 # Some zero-height path patches deliberately share disjoint WORLD ground mesh, so equivalent represented patch is documented.
 omitted=sorted(set(x['id'] for x in d['layout']['features'])-names)
 assert all(next(f for f in d['layout']['features'] if f['id']==id)['height']==0 for id in omitted),(k,omitted)
 bound=q['actual_feature_mesh_bounds'];support=None
 if d['layout_family']=='testing':support={'feature':'P03 Test stone','support':'P02 Dais','bottom_z':bound['P03'][2][0],'support_top_z':bound['P02'][2][1]}
 if d['layout_family']=='test_dais':support={'feature':'P02 Measuring stone','support':'P01 Platform','bottom_z':bound['P02'][2][0],'support_top_z':bound['P01'][2][1]}
 if support: support['gap_mm']=round((support['bottom_z']-support['support_top_z'])*1000,6);assert abs(support['gap_mm'])<.001
 clear=P/'qa'/('clearance_'+k+'.json');clearance=json.loads(clear.read_text()) if clear.exists() else None
 if clearance:assert clearance['pass'],k
 rs.append({'occurrence_id':k,'canonical_location':q['canonical_location'],'family':q['layout_family'],'exact_metadata_sha256':sha(m),'actual_render_sha256':sha(r/'Hero.png'),'actual_pixel_sha256':h,'actual_blend_sha256':sha(r/'Occurrence.blend'),'three_sha256':sha(r/'ThreeMesh.json'),'feature_ids_represented':sorted(names),'shared_WORLD_path_patch_ids':omitted,'stone_support_scope':support,'frontage_dressing_clearance_scope':clearance,'visual_correction':q.get('visual_correction'),'state':'OCCURRENCE_CINEMATIC_DRAFT_UNAPPROVED'})
 shutil.copyfile(r/'Hero.png',S/(k+'.png'));shutil.copyfile(r/'Hero.png',P/'qa/png'/(k+'.png'));shutil.copyfile(r/'ThreeMesh.json',P/'qa/three'/(k+'.json'))
(P/'qa/priority_occurrence_qa.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2));(P/'qa/expected.tsv').write_text(''.join(k+' draft 768 480\n' for k in keys))
font='/usr/share/fonts/truetype/dejavu/';big=ImageFont.truetype(font+'DejaVuSans-Bold.ttf',29);med=ImageFont.truetype(font+'DejaVuSans-Bold.ttf',17);small=ImageFont.truetype(font+'DejaVuSans.ttf',13)
W=1280;tw=256;th=220
im=Image.new('RGB',(W,2*th+76),'#132027');d=ImageDraw.Draw(im);d.text((12,8),'ARKIES | 10 exact early-scene location candidates',font=big,fill='#ecdebc');d.text((12,47),'Actual 768x480 native Blender stills | exact canonical layouts | scene-specific dressing and camera | all unapproved',font=small,fill='#c4d4d8')
for i,k in enumerate(keys):
 x=i%5*tw;y=i//5*th+76;v=Image.open(R/k/'Hero.png').convert('RGB');v.thumbnail((tw-6,th-48),Image.Resampling.LANCZOS);im.paste(v,(x+3,y))
 d.text((x+5,y+th-49),k,font=med,fill='#e0c590');label=rs[i]['canonical_location'];d.text((x+5,y+th-28),label[:31],font=small,fill='#e7e4db')
im.save(D/'ARKIES_10_Early_Occurrence_Cinematic_Review.jpg',quality=92,optimize=True)
# Compare actual failure diagnostics and repaired stills, same exact canonical occurrence; camera may change.
bs=[('E001_S3',P/'qa/noticeboard_prior/Hero.png','Noticeboard BVH overlap repaired'),('E003_S1',P/'qa/initial_rejected/E003_S1/Hero.png','Grass moved clear of house'),('E003_S3',P/'qa/initial_rejected/E003_S3/Hero.png','Food stone moved clear of house'),('E005_S1',P/'qa/initial_rejected/E005_S1/Hero.png','Well framing corrected')]
im=Image.new('RGB',(1100,4*230+76),'#132027');d=ImageDraw.Draw(im);d.text((12,8),'ARKIES | Actual rejected -> corrected occurrence previews',font=big,fill='#ecdebc');d.text((12,47),'Native source corrections and diagnostic rerenders; camera may differ. Still design review only.',font=small,fill='#c4d4d8')
for i,(k,old,label) in enumerate(bs):
 y=i*230+76
 for j,p in enumerate((old,R/k/'Hero.png')):
  v=Image.open(p).convert('RGB');v.thumbnail((540,201),Image.Resampling.LANCZOS);im.paste(v,(j*550+5+(540-v.width)//2,y));d.text((j*550+7,y+205),k+' | '+('before: rejected' if j==0 else label),font=med,fill='#e8d7ab')
im.save(D/'ARKIES_Early_Occurrences_Source_Corrections.jpg',quality=90,optimize=True)
# deterministic 2-scene source batches, <=4MiB parts.
def add(z,p,arc):
 info=zipfile.ZipInfo(arc,date_time=(2026,12,27,0,0,0));info.external_attr=0o100644<<16;z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
packs=[]
for i in range(0,len(keys),2):
 ids=keys[i:i+2];p=A/('ARKIES_Early_Occurrence_Source_'+str(i//2+1).zfill(2)+'.zip')
 with zipfile.ZipFile(p,'w') as z:
  for k in ids:
   for n in ('Hero.png','Occurrence.blend','ThreeMesh.json','QA.json'):add(z,R/k/n,k+'/'+n)
   add(z,M/(k+'_Place.json'),k+'/Exact_place_metadata.json')
 assert zipfile.ZipFile(p).testzip() is None
 parts=[]
 if p.stat().st_size<=4*1024*1024:parts=[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}]
 else:
  with p.open('rb') as f:
   j=1
   while (b:=f.read(4*1024*1024)):
    a=p.with_name(p.name+f'.part{j:02d}');a.write_bytes(b);parts.append({'name':a.name,'bytes':len(b),'sha256':sha(a)});j+=1
 packs.append({'name':p.name,'occurrences':ids,'bytes':p.stat().st_size,'sha256':sha(p),'parts':parts})
(A/'EARLY_OCCURRENCE_SOURCE_SHA256.json').write_text(json.dumps(packs,indent=2));print('verified',len(rs),'distinct images',len(packs),'archives',sum(len(p['parts']) for p in packs),'parts',sum(p['bytes'] for p in packs),'bytes')
