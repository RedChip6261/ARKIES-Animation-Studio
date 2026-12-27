
from pathlib import Path
import subprocess,math,struct,json,hashlib,zipfile,collections,textwrap
from PIL import Image,ImageDraw,ImageFont,ImageStat
import numpy as np
P=Path('/workspace/scratch/06e52428a14f/prop_review');A=P/'cinematic_v2'/'all';A.mkdir(exist_ok=True);(A/'pages').mkdir(exist_ok=True)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def FONT(n,b=False):return ImageFont.truetype(B if b else F,n)
es=json.loads((P/'inventory.json').read_text());geo={x['id']:x for x in json.loads((A/'geometry_revision.json').read_text())}
audit=json.loads((A/'full_geometry_audit.json').read_text());ad={e['id']:e for e in audit['items']}
qa=[];out=[]
for e in es:
    id=e['id'];adict=ad[id];entry=dict(e)
    entry.update(geometry_revision=geo[id]['geometry_changes'],dimensions_m=adict['after']['dimensions'],objects=adict['after']['objects'],preview_files=[id+'_warm_front3q.png',id+'_warm_reverse3q.png'],neutral_file=id+'_neutral_front.png',review_status='NATIVE SOURCE CANDIDATE - CONTACT AND STYLE APPROVAL PENDING' if id<='P015' else 'REVISED CONCEPT - ARTISTIC APPROVAL PENDING')
    out.append(entry)
    vq=[]
    for file in entry['preview_files']:
        im=Image.open(A/'renders'/file).convert('RGB');assert im.size==(400,400)
        arr=np.array(im,dtype=np.int16);cov=float((np.max(np.abs(arr-arr[0,0]),axis=2)>12).mean())
        vq.append(dict(file=file,coverage=round(cov,4),stddev=[round(x,3) for x in ImageStat.Stat(im).stddev],sha256=hashlib.sha256((A/'renders'/file).read_bytes()).hexdigest(),nonblank=cov>.004 and max(ImageStat.Stat(im).stddev)>2))
    nf=A/'neutral'/entry['neutral_file']
    if nf.exists():
        im=Image.open(nf).convert('RGB');assert im.size==(320,320);arr=np.array(im,dtype=np.int16);nc=float((np.max(np.abs(arr-arr[0,0]),axis=2)>12).mean())
    else:nc=None
    qa.append(dict(id=id,views=vq,neutral_coverage=nc,both_nonblank=all(v['nonblank'] for v in vq),distinct=vq[0]['sha256']!=vq[1]['sha256']))
(A/'inventory.json').write_text(json.dumps(out,indent=2))
(A/'render_qa.json').write_text(json.dumps(qa,indent=2))
# All actual rendered contact pages. Native and draft tags stay visible.
def paste(im,path,x,y,w,h):
    pic=Image.open(path).convert('RGB');pic.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2))
def contact(prefix,kind='front',batchsize=12,ncols=4):
    for batch in range(math.ceil(len(out)/batchsize)):
        chunk=out[batch*batchsize:batch*batchsize+batchsize]
        w=1170;cw=(w-30)//ncols;ch=314 if ncols==4 else 205;rows=math.ceil(len(chunk)/ncols);h=90+rows*ch
        im=Image.new('RGB',(w,h),'#111d26');dr=ImageDraw.Draw(im)
        dr.text((24,17),'ARKIES / CINEMATIC PROP REVIEW',font=FONT(26,True),fill='#efd6a2')
        dr.text((24,53),f'{kind.upper()} · Page {batch+1} · 67 asset/state entries · no blanket approval',font=FONT(16),fill='#a9bec8')
        for j,e in enumerate(chunk):
            x=15+(j%ncols)*cw;y=90+(j//ncols)*ch
            dr.rounded_rectangle((x,y,x+cw-6,y+ch-5),radius=10,fill='#293943')
            if kind=='neutral':f=A/'neutral'/e['neutral_file']
            elif kind=='reverse':f=A/'renders'/e['preview_files'][1]
            else:f=A/'renders'/e['preview_files'][0]
            if f.exists():paste(im,f,x+6,y+4,cw-18,ch-60)
            else:dr.text((x+8,y+40),'Missing neutral view',font=FONT(13),fill='#cf786d')
            words=textwrap.wrap(e['id']+'  '+e['label'],width=29 if ncols==4 else 20)
            for i,line in enumerate(words[:2]):dr.text((x+8,y+ch-52+i*16),line,font=FONT(14 if ncols==4 else 12,True),fill='#f2e2c6')
            dr.text((x+8,y+ch-18),'SOURCE CANDIDATE' if e['id']<='P015' else 'REVISED DRAFT',font=FONT(11 if ncols==4 else 9),fill='#98cdb7' if e['id']<='P015' else '#efb87a')
        im.save(A/'pages'/f'{prefix}_{batch+1:02}.jpg',quality=90,optimize=True)
contact('ARKIES_Props_Cinematic','front')
contact('QA_Cinematic_Reverse','reverse',24,6)
contact('QA_Neutral_Shapes','neutral',24,6)
# Exact E002 before-to-styled matched angles (same nominal camera axis, different framing/background as labeled).
native=out[:15];w=1440;rows=5;rh=310;im=Image.new('RGB',(w,rows*rh+82),'#121c24');dr=ImageDraw.Draw(im)
dr.text((18,18),'ARKIES / Episode 2 exact prop identity and lookdev',font=FONT(27,True),fill='#ecd1a2');dr.text((18,52),'Original static snapshot  →  neutral revised shape  →  cinematic shader (same nominal scale; not a pose test)',font=FONT(16),fill='#a3bcc5')
for j,e in enumerate(native):
    x=12+(j%3)*474;y=82+(j//3)*rh;dr.rounded_rectangle((x,y,x+466,y+rh-8),radius=9,fill='#243642')
    files=[P/'renders'/(e['id']+'_front3q.png'),A/'neutral'/e['neutral_file'],A/'renders'/e['preview_files'][0]]
    for i,f in enumerate(files):
        if f.exists():paste(im,f,x+4+i*153,y+37,148,188)
        dr.text((x+10+i*153,y+228),['SOURCE','GRAY SHAPE','STYLED'][i],font=FONT(12,True),fill='#c5d9dd')
    dr.text((x+10,y+9),e['id']+' '+e['label'],font=FONT(19,True),fill='#f1e1c9')
    dr.text((x+8,y+254),'Max bbox change: %.5f mm'%(ad[e['id']]['bbox_delta_m']*1000),font=FONT(14),fill='#a8cabd')
    dr.text((x+8,y+275),'Exact source snapshot; user style approval pending',font=FONT(12),fill='#e8bb87')
im.save(A/'ARKIES_E002_Props_Before_After.jpg',quality=91,optimize=True)
# Geometry validator uses actual exported evaluated triangle arrays and actual 400px previews.
with open(A/'mesh_qa.bin','wb') as f:
    f.write(struct.pack('<I',len(out)))
    for e in out:
        rows=json.loads((A/'renders'/(e['id']+'.mesh.json')).read_text());f.write(e['id'].encode());f.write(struct.pack('<I',len(rows)))
        for row in rows:
            f.write(struct.pack('<II',len(row['vertices']),len(row['indices'])))
            for v in row['vertices']:f.write(struct.pack('<fff',*v))
            for t in row['indices']:f.write(struct.pack('<III',*t))
summary=dict(assets=len(out),native_exact_snapshots=15,revised_concepts=52,actual_styled_blender_stills=sum(len(e['views']) for e in qa),both_views_nonblank=sum(e['both_nonblank'] for e in qa),distinct_view_hashes=sum(e['distinct'] for e in qa),actual_neutral_shape_stills=sum(q['neutral_coverage'] is not None for q in qa),native_bbox_max_delta_mm=audit['native_bbox_max_delta_m']*1000,native_unique_world_coordinates_identical=audit['native_exact_world_coordinate_sets'],portrait_packed_image_exact=audit['portrait_exact'],technical_totals=audit['totals'],notes='Static visual and source QA only. Native exact snapshots retain physical envelopes; draft props require art and story-state review. Character contact, animations, cloth collisions, temporal continuity and Android WebGL not verified here.')
(A/'summary.json').write_text(json.dumps(summary,indent=2))
print(summary)

