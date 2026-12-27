from pathlib import Path
import json, hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f=ImageFont.truetype(FONT,22);fb=ImageFont.truetype(FONT,30)
for p in sorted(OUT.iterdir()):
 if not (p/'metadata.json').exists():continue
 m=json.loads((p/'metadata.json').read_text());im=Image.new('RGB',(1800,1340),'#22232d');d=ImageDraw.Draw(im)
 title=m['role'].replace('_',' ').title()
 d.text((24,20),f'ARKIES  /  ADRISHYA AGNI  /  {title.upper()}',font=fb,fill='#f7d7a1')
 d.text((24,65),'NATIVE ORGANIC MESH PROPOSAL — NOT PRODUCTION-APPROVED',font=f,fill='#e0ad8b')
 for i,k in enumerate(['front','threequarter','side','back']):
  q=Image.open(p/(k+'.jpg'));q.thumbnail((428,728));x=20+i*445;im.paste(q,(x,110));d.text((x,820),k.upper(),font=f,fill='#f2d5ab')
 for j,k in enumerate(['face','face34']):
  q=Image.open(p/(k+'.jpg'));q.thumbnail((405,435));im.paste(q,(20+j*425,870))
 d.text((885,870),'IDENTITY: '+title,font=fb,fill='#f7d7a1')
 from textwrap import wrap
 lines=wrap(m['design']['details'],58)
 for i,line in enumerate(lines):d.text((885,926+i*32),line,font=f,fill='white')
 y=926+len(lines)*32+20
 d.text((885,y),f"Topology: {m['verts']:,} vertices / {m['quad_faces']:,} quads",font=f,fill='white')
 d.text((885,y+35),'Source: CC0 MakeHuman body + original sculpt + cloth mesh',font=f,fill='white')
 d.text((885,y+70),'Still review only. Motion, expression, cloth QA incomplete.',font=f,fill='#ffb3a1')
 im.save(p/'review_sheet.jpg',quality=92,subsampling=0)
 print(p.name,(p/'review_sheet.jpg').stat().st_size)
