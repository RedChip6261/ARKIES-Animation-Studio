import csv, pathlib, hashlib, json, shutil, zipfile, sys, math
from PIL import Image, ImageDraw,ImageFont,ImageStat,ImageOps
import numpy as np
B=pathlib.Path(__file__).resolve().parents[1];PREFLIGHT=B.parent/'place_sheets'
if not PREFLIGHT.is_dir():PREFLIGHT=B.parent/'places_recovery'
M=PREFLIGHT/'generated/metadata'
D=B/'delivery';G=B/'gallery';G.mkdir(exist_ok=True);(G/'images').mkdir(exist_ok=True);(G/'metadata').mkdir(exist_ok=True)
for x in ('vendor','geometry'):
 d=G/x
 if not d.exists():d.symlink_to(B/x,target_is_directory=True)
records=[]
fonts='/usr/share/fonts/truetype/dejavu/'
F=ImageFont.truetype(fonts+'DejaVuSans-Bold.ttf',16);FS=ImageFont.truetype(fonts+'DejaVuSans.ttf',13);FB=ImageFont.truetype(fonts+'DejaVuSans-Bold.ttf',25)
sub=lambda s,n:s if len(s)<=n else s[:n-1]+'…'
for p in sorted(M.glob('*_Place.json')):
 d=json.loads(p.read_text());k=d['place_sheet_id'];native=bool(d.get('native_source'));src=B/'renders'/f'{k}.png'
 if native:
  nsrc=PREFLIGHT/d['native_source']['environment_still'];shutil.copyfile(nsrc,src)
  assert hashlib.sha256(nsrc.read_bytes()).digest()==hashlib.sha256(src.read_bytes()).digest()
 if not src.exists():continue
 im=Image.open(src);im.load();assert im.format=='PNG';im=im.convert('RGB')
 a=np.array(im,dtype=np.int16)
 stat=ImageStat.Stat(im);pix=hashlib.sha256(im.tobytes()).hexdigest()
 cov=0;edge=0
 if not native:
  bg=np.median(np.concatenate([a[:3,:,:].reshape(-1,3),a[-3:,:,:].reshape(-1,3),a[:,:3,:].reshape(-1,3),a[:,-3:,:].reshape(-1,3)]),axis=0)
  mask=np.max(np.abs(a-bg[None,None,:]),axis=2)>23
  cov=float(mask.mean())
  edge=int(mask[:2,:].sum()+mask[-2:,:].sum()+mask[:,:2].sum()+mask[:,-2:].sum())
  meshdata=json.loads((B/'geometry'/f'{k}.json').read_text())
  assert meshdata['occurrence']==k
  for mesh in meshdata['meshes']:
   assert len(mesh['vertices_mm'])%3==0 and len(mesh['indices'])%3==0 and max(mesh['indices'])<len(mesh['vertices_mm'])//3
  assert im.size==(512,384)
  assert cov>.08 and max(stat.stddev)>9,(k,cov,stat.stddev)
 jpg=G/'images'/f'{k}.jpg';im.save(jpg,quality=89,optimize=True,subsampling=0)
 shutil.copyfile(p,G/'metadata'/p.name)
 rec=dict(id=k,episode=d['episode'],scene=d['scene'],location=d['canonical_location'],family=d['layout_family'],time=d.get('canonical_time_variant'),status='NATIVE_REFERENCE_UNAPPROVED' if native else 'DRAFT_BLENDER_LAYOUT_UNAPPROVED',native=native,w=im.width,h=im.height,image=f'images/{k}.jpg',geometry=None if native else f'geometry/{k}.json',metadata=f'metadata/{p.name}',sha256_png=hashlib.sha256(src.read_bytes()).hexdigest(),sha256_pixels=pix,coverage=round(cov,4),edge_pixels=edge,appearance_review='all occurrence contact sheets inspected; draft-only; production design and continuity unapproved')
 records.append(rec)
if len(records)!=324:print('partial',len(records));sys.exit(2)
assert len({r['sha256_pixels'] for r in records})==324
(B/'qa'/'expected.tsv').write_text(''.join(f"{r['id']} {'native' if r['native'] else 'draft'} {r['w']} {r['h']}\n" for r in records))
(B/'qa'/'render_pixel_qa.json').write_text(json.dumps(records,indent=2))
with (B/'qa'/'render_pixel_qa.csv').open('w') as f:
 wr=csv.DictWriter(f,fieldnames=list(records[0]));wr.writeheader();wr.writerows(records)
G.joinpath('catalog_data.js').write_text('const CATALOG='+json.dumps(records,separators=(',',':'))+';\n')
shutil.copyfile(B/'source'/'index.html',G/'index.html');shutil.copyfile(B/'source'/'viewer.js',G/'viewer.js')
# every unique family occurrence, plus exact native sources, in parent preview
keys=['E001_S1','E003_S1','E006_S1','E008_S2','E009_S1','E013_S1','E017_S2','E019_S3','E023_S1','E044_S1','E072_S1','E078_S1','E085_S3','E087_S1','E091_S1','E094_S3','E002_S1','E002_S2','E002_S3']
def montage(recs,path,cols=4,tw=280,th=225,header='ARKIES | Blender place layout catalog • UNAPPROVED'):
 rows=(len(recs)+cols-1)//cols;out=Image.new('RGB',(cols*tw,rows*th+65),'#161e25');draw=ImageDraw.Draw(out)
 draw.text((14,10),header,font=FB,fill='#f1e3c9')
 draw.text((14,41),'Native E002 environment references; all other frames are occurrence-specific 3D layout proposals, not approved backgrounds.',font=FS,fill='#b0c3cd')
 for i,r in enumerate(recs):
  x=(i%cols)*tw;y=(i//cols)*th+65
  im=Image.open(G/r['image']).convert('RGB');im.thumbnail((tw-12,th-45),Image.Resampling.LANCZOS)
  out.paste(im,(x+(tw-im.width)//2,y))
  a=y+th-40
  draw.text((x+7,a),r['id']+' | '+('NATIVE' if r['native'] else 'DRAFT'),font=F,fill='#f3dfb8' if r['native'] else '#a9d2d1')
  label=r['location']
  while draw.textlength(label,font=FS)>tw-14:label=label[:-2]+'…' if label.endswith('…') else label[:-1]+'…'
  draw.text((x+7,a+20),label,font=FS,fill='#ede8e1')
 out.save(path,quality=89,optimize=True)
lookup={r['id']:r for r in records}
montage([lookup[k] for k in keys],D/'ARKIES_Place_Render_Review.jpg')
Q=B/'qa'
for start in range(0,324,54):montage(records[start:start+54],Q/f'review_{start//54+1:02}.jpg',6,210,175,header=f'ARKIES | occurrence review {start+1}–{min(start+54,324)}')
# Pack all 324 JPGs, exact metadata, geometry, source, offline threejs. Full series indexed in repo/gallery.
packs=[]
for start in range(0,324,36):
 part=records[start:start+36];part_data='const CATALOG='+json.dumps(part,separators=(',',':'))+';\n'
 out=D/f'ARKIES_Place_Renders_E{int(part[0]["episode"][1:]):03d}-E{int(part[-1]["episode"][1:]):03d}.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  z.writestr('catalog_data.js',part_data)
  for x in ('index.html','viewer.js'):z.write(G/x,x)
  for x in ('three.module.min.js','three.core.min.js','LICENSE-Three.txt'):z.write(G/'vendor'/x,'vendor/'+x)
  for r in part:
   for k in ('image','geometry','metadata'):
    if r[k]:z.write(G/r[k],r[k])
   if r['native']:
    z.write(B/'renders'/f'{r["id"]}.png','native/'+r['id']+'.png')
  z.write(B/'source'/'render_catalog.py','source/render_catalog.py')
  z.write(B/'source'/'verify_render_png.cpp','source/verify_render_png.cpp')
  z.writestr('README.txt','Review only. Extract archive; index.html lists actual Blender stills. To open interactive 3D, serve the extracted folder with a local HTTP server (e.g. python -m http.server 8000), then open localhost:8000. Native E002 stills are exact source references, no geometry substitution. All drafts unapproved; do not use for final animation or merge physical set identity by label. Original PNGs and Blender renderer retained in the production checkpoint.\n')
 packs.append(dict(file=out.name,bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),rows=len(part)))
 assert out.stat().st_size<5*1024*1024,(out,out.stat().st_size)
(D/'PACKS_SHA256.json').write_text(json.dumps(packs,indent=2))
print('READY',len(records),'native',sum(r['native'] for r in records),'draft',sum(not r['native'] for r in records),'unique decoded',len(set(r['sha256_pixels'] for r in records)),'edge flagged',sum(r['edge_pixels']>3 for r in records),'bytes',sum(x['bytes'] for x in packs))
