"""Verify and package 23 additional first-arc occurrence-specific native environment candidates."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat
import hashlib,json,zipfile,shutil
B=Path(__file__).resolve().parents[2];P=B/'occurrence_priority';R=P/'renders';D=P/'delivery';A=D/'arc_archives';A.mkdir(exist_ok=True);S=D/'stills';S.mkdir(exist_ok=True);M=B.parent/'places_recovery/generated/metadata'
if not M.is_dir():M=B.parent/'place_sheets/generated/metadata'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
keys=[f'E{e:03d}_S{n}' for e in range(5,13) for n in range(1,4) if (e,n)!=(5,1)];assert len(keys)==23
(P/'qa/arc_png').mkdir(exist_ok=True);(P/'qa/arc_three').mkdir(exist_ok=True);rs=[];pixels=set()
support=json.load(open(P/'qa/arc_support_qa.json'));support_by={q['occurrence']:q for q in support};room=json.load(open(P/'qa/room_aperture_qa.json'));assert room['pass']
for k in keys:
 f=R/k;q=json.loads((f/'QA.json').read_text());mp=M/(k+'_Place.json');d=json.loads(mp.read_text());assert q['source_sha256']==sha(mp) and q['exact_layout_features']==d['layout']['features'] and q['occurrence_id']==k
 im=Image.open(f/'Hero.png').convert('RGB');im.load();assert im.size==(768,480) and max(ImageStat.Stat(im).stddev)>6 and q['actual_render_sha256']==sha(f/'Hero.png');ph=hashlib.sha256(im.tobytes()).hexdigest();assert ph not in pixels;pixels.add(ph)
 mesh=json.loads((f/'ThreeMesh.json').read_text());assert mesh['occurrence']==k
 feature_names={g['group'].split()[0] for g in mesh['meshes'] if g['group'].startswith('P')};omitted=sorted({a['id'] for a in d['layout']['features']}-feature_names)
 assert all(next(a for a in d['layout']['features'] if a['id']==id)['height']==0 for id in omitted),(k,omitted)
 clr=P/'qa'/('clearance_'+k+'.json');clear=json.loads(clr.read_text()) if clr.exists() else None
 if clear:assert clear['pass']
 rs.append({'occurrence_id':k,'canonical_location':q['canonical_location'],'family':q['layout_family'],'source_sha256':sha(mp),'actual_render_sha256':sha(f/'Hero.png'),'actual_decoded_pixel_sha256':ph,'actual_blend_sha256':sha(f/'Occurrence.blend'),'three_mesh_sha256':sha(f/'ThreeMesh.json'),'feature_groups':sorted(feature_names),'shared_WORLD_path_patch_ids':omitted,'scene_specific_director_proposal':q['scene_specific_director_proposal'],'source_correction':q.get('visual_correction'),'scoped_support_check':support_by.get(k),'scoped_room_aperture_check':room if k=='E008_S1' else None,'scoped_house_dressing_bvh':clear,'state':'EXACT_OCCURRENCE_CINEMATIC_DRAFT_UNAPPROVED','visual_approval':False})
 shutil.copyfile(f/'Hero.png',S/(k+'.png'));shutil.copyfile(f/'Hero.png',P/'qa/arc_png'/(k+'.png'));shutil.copyfile(f/'ThreeMesh.json',P/'qa/arc_three'/(k+'.json'))
(P/'qa/arc_occurrence_qa.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2));(P/'qa/arc_expected.tsv').write_text(''.join(k+' draft 768 480\n' for k in keys))
font='/usr/share/fonts/truetype/dejavu/';f1=ImageFont.truetype(font+'DejaVuSans-Bold.ttf',28);f2=ImageFont.truetype(font+'DejaVuSans-Bold.ttf',17);f3=ImageFont.truetype(font+'DejaVuSans.ttf',13)
W=1280;tw=320;th=250
for i in range(0,len(keys),8):
 batch=keys[i:i+8];im=Image.new('RGB',(W,2*th+66),'#142027');draw=ImageDraw.Draw(im);draw.text((13,8),f'ARKIES | First-arc occurrence candidates {i+1}-{min(i+8,len(keys))} / 23',font=f1,fill='#eaddbf');draw.text((13,43),'Actual 768x480 native Blender stills | scene-specific static dressing | not approved for storyboard or animation',font=f3,fill='#c3d4d8')
 for j,k in enumerate(batch):
  x=j%4*tw;y=j//4*th+66;v=Image.open(R/k/'Hero.png').convert('RGB');v.thumbnail((tw-8,th-48),Image.Resampling.LANCZOS);im.paste(v,(x+4,y))
  q=rs[i+j];draw.text((x+6,y+th-42),k,font=f2,fill='#e1c990');s=q['canonical_location']
  while draw.textlength(s,font=f3)>tw-10:s=s[:-2]+'…' if not s.endswith('…') else s[:-2]+'…'
  draw.text((x+6,y+th-21),s,font=f3,fill='#e4e5df')
 im.save(D/f'ARKIES_FirstArc_Occurrences_{i+1:02d}-{min(i+8,len(keys)):02d}.jpg',quality=92,optimize=True)
# Six actual source correction comparisons, sometimes revised camera. No synthetic stills.
examples=[('E007_S1','Bank step black artifact repaired'),('E008_S1','Cool actual window illumination'),('E008_S2','Forest fork union removes seam'),('E008_S3','Connected arch and curved roots'),('E009_S3','Connected column shaft/plinth'),('E009_S2','Closed rear masonry gaps + clay wick')]
im=Image.new('RGB',(1100,len(examples)*222+68),'#142027');draw=ImageDraw.Draw(im);draw.text((12,8),'First arc | actual source corrections',font=f1,fill='#ecdebd');draw.text((12,43),'Rejected diagnostics -> actual native corrected stills. Art approval remains open.',font=f3,fill='#c2d2d8')
for i,(k,label) in enumerate(examples):
 y=i*222+68
 for j,p in enumerate((P/'qa/arc_rejected'/k/'Hero.png',R/k/'Hero.png')):
  v=Image.open(p).convert('RGB');v.thumbnail((535,191),Image.Resampling.LANCZOS);im.paste(v,(j*550+5+(535-v.width)//2,y));draw.text((j*550+8,y+195),k+' | '+('before' if j==0 else label),font=f2,fill='#e2d2ab')
im.save(D/'ARKIES_FirstArc_Source_Corrections.jpg',quality=90,optimize=True)
def add(z,p,arc):
 info=zipfile.ZipInfo(arc,date_time=(2026,12,27,0,0,0));info.external_attr=0o100644<<16;z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
packs=[]
for i in range(0,len(keys),3):
 ids=keys[i:i+3];p=A/f'ARKIES_FirstArc_Source_{i//3+1:02d}.zip'
 with zipfile.ZipFile(p,'w') as z:
  for k in ids:
   for n in ('Hero.png','Occurrence.blend','ThreeMesh.json','QA.json'):add(z,R/k/n,k+'/'+n)
   add(z,M/(k+'_Place.json'),k+'/Exact_place_metadata.json')
 assert zipfile.ZipFile(p).testzip() is None
 parts=[]
 if p.stat().st_size<=4*1024*1024:parts=[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}]
 else:
  with p.open('rb') as f:
   n=1
   while (b:=f.read(4*1024*1024)):
    a=p.with_name(p.name+f'.part{n:02d}');a.write_bytes(b);parts.append({'name':a.name,'bytes':len(b),'sha256':sha(a)});n+=1
 packs.append({'name':p.name,'occurrences':ids,'bytes':p.stat().st_size,'sha256':sha(p),'parts':parts})
(A/'FIRST_ARC_SOURCE_SHA256.json').write_text(json.dumps(packs,indent=2))
print('ARC_VERIFIED',len(rs),'distinct',len(pixels),'source_archives',len(packs),'parts',sum(len(x['parts']) for x in packs),'bytes',sum(x['bytes'] for x in packs))
