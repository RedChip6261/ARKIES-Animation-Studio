
from pathlib import Path
import json,struct,subprocess,hashlib,collections,zipfile,math, numpy as np, textwrap
from PIL import Image,ImageDraw,ImageFont,ImageStat
P=Path('.')
es=json.loads((P/'inventory.json').read_text())
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
qa=[]
with open('mesh_qa.bin','wb') as f:
    f.write(struct.pack('<I',len(es)))
    for e in es:
        rows=json.loads((P/'renders'/(e['id']+'.mesh.json')).read_text());f.write(e['id'].encode());f.write(struct.pack('<I',len(rows)))
        for r in rows:
            f.write(struct.pack('<II',len(r['vertices']),len(r['indices'])))
            for v in r['vertices']:f.write(struct.pack('<fff',*v))
            for t in r['indices']:f.write(struct.pack('<III',*t))
        thumbs=[]
        for file in e['preview_files']:
            im=Image.open(P/'renders'/file).convert('RGB');assert im.size==(360,360)
            # Background sampled from corners; report coverage and uniqueness, not quality.
            arr=np.array(im,dtype=np.int16);cov=float((np.max(np.abs(arr-arr[0,0]),axis=2)>10).mean())
            thumbs.append({'file':file,'coverage':round(cov,4),'sha256':hashlib.sha256((P/'renders'/file).read_bytes()).hexdigest(),'stddev':ImageStat.Stat(im).stddev})
        qa.append({'id':e['id'],'views':thumbs,'nonblank':all(t['coverage']>.004 and max(t['stddev'])>2 for t in thumbs),'different_views':thumbs[0]['sha256']!=thumbs[1]['sha256']})
with open('cpp_geometry_validation.csv','w') as f:subprocess.run(['./validate_mesh','mesh_qa.bin'],stdout=f,check=True)
(P/'qa.json').write_text(json.dumps(qa,indent=2))
# Contact pages, 12 designs per page; each native render visible at 282 px.
(P/'pages').mkdir(exist_ok=True)
for batch in range(math.ceil(len(es)/12)):
    chunk=es[batch*12:batch*12+12]
    w=1170;h=90+3*315
    im=Image.new('RGB',(w,h),'#101923');d=ImageDraw.Draw(im)
    d.text((25,20),'ARKIES   /   PROP REVIEW',font=ImageFont.truetype(B,29),fill='#f1d0a0')
    d.text((25,58),f'Page {batch+1}   ·   Actual Blender stills   ·   draft/approval state labelled',font=ImageFont.truetype(F,16),fill='#a8bcc8')
    for j,e in enumerate(chunk):
        x=15+(j%4)*286;y=90+(j//4)*315
        d.rounded_rectangle((x,y,x+280,y+307),radius=9,fill='#26333d')
        photo=Image.open(P/'renders'/e['preview_files'][0]).convert('RGB');photo.thumbnail((260,237))
        im.paste(photo,(x+(280-photo.width)//2,y+4))
        name=e['id']+'  '+e['label']
        font=ImageFont.truetype(B,14)
        words=textwrap.wrap(name,width=30)
        for ni,line in enumerate(words[:2]):d.text((x+9,y+246+ni*16),line,font=font,fill='#f5e6cb')
        d.text((x+9,y+285),'SOURCE SNAPSHOT' if e['kind'].startswith('NATIVE') else 'NEW DESIGN DRAFT',font=ImageFont.truetype(F,12),fill='#9dd4c1' if e['kind'].startswith('NATIVE') else '#f0b985')
    im.save(P/'pages'/f'ARKIES_Props_Page_{batch+1:02}.jpg',quality=91,optimize=True)
# Key native snapshots larger and both angles in individual sheet.
native=[e for e in es if e['kind'].startswith('NATIVE')]
w=1220;h=76+len(native)*218
im=Image.new('RGB',(w,h),'#101923');d=ImageDraw.Draw(im)
d.text((20,18),'ARKIES / Episode 2 · exact native prop snapshots',font=ImageFont.truetype(B,25),fill='#e4c795')
for j,e in enumerate(native):
    y=76+j*218
    d.rounded_rectangle((10,y,1210,y+210),radius=8,fill='#243440')
    for i,fn in enumerate(e['preview_files']):
        photo=Image.open(P/'renders'/fn).convert('RGB');photo.thumbnail((202,202));im.paste(photo,(18+i*214,y+4))
    d.text((463,y+25),e['id']+' · '+e['label'],font=ImageFont.truetype(B,21),fill='#f2e5ce')
    d.text((463,y+58),'Source frame '+str(e['source_frame'])+' · '+str(e['objects'])+' sections',font=ImageFont.truetype(F,15),fill='#d3dbe0')
    d.text((463,y+84),'Dimensions mm  '+' × '.join(str(round(v*1000)) for v in e['dimensions_m']),font=ImageFont.truetype(F,15),fill='#9cbbc9')
    d.text((463,y+114),'Original source preserved; isolated rendered snapshot',font=ImageFont.truetype(F,14),fill='#e5c089')
im.save('ARKIES_E002_Exact_Props.jpg',quality=89,optimize=True)
# Distinct exact source + concept items. Include all evidence matches but do not claim exhaustive nouns.
summary={'canonical_episodes':108,'canonical_beats':972,'rendered_assets':len(es),'native_snapshots':len(native),'concepts':len(es)-len(native),'actual_blender_stills':sum(len(e['preview_files']) for e in es),'nonblank_both_views':sum(q['nonblank'] for q in qa),'distinct_view_hashes':sum(q['different_views'] for q in qa),'matched_beat_ids':len({o['beat_id'] for e in es for o in e['occurrences']}),'unmatched_notes':'Broader environmental landmarks, living flora/fauna, magical events and unresolved variant-specific props need individual review. Regex scene matches are candidate evidence, not final continuity links. No blanket placement, grip, or animation approval.'}
(P/'summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))

