"""Losslessly checkpoint exact completed native frames (CRC + pixel image integrity + byte hashes)."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,zipfile,sys
P=Path(__file__).resolve().parent;seg=sys.argv[1]
dirs={'pour':'pour_benchmark_frames','thread':'thread_benchmark_frames','opening':'opening_recovery_frames','cup':'cup_recovery_frames'}
a,b=map(int,sys.argv[2:4]);d=P/'scripts'/dirs[seg];rows=[];items=[]
for n in range(a,b+1):
 f=d/f'{n:04d}.png';data=f.read_bytes();assert data.endswith(b'IEND\xaeB`\x82'),f
 with Image.open(f)as im:assert im.size==(180,320);im.verify()
 rows.append({'source_frame':n,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)});items.append((f.name,data))
out=P/f'E002_Recovery_{seg}_{a:04d}-{b:04d}_Native24.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_STORED)as z:
 for name,data in items:z.writestr(name,data)
 z.writestr('manifest.json',json.dumps({'segment':seg,'native_size':[180,320],'fps':24,'frames':rows},indent=2))
with zipfile.ZipFile(out)as z:
 assert z.testzip()is None and all(hashlib.sha256(z.read(name)).digest()==hashlib.sha256(data).digest()for name,data in items)
print(out, out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
# contact sheet for actual per-frame review, independently of archive.
n=len(items);cols=6;rowsn=(n+cols-1)//cols
im=Image.new('RGB',(cols*120,rowsn*232),'white');dd=ImageDraw.Draw(im)
for i,(name,data) in enumerate(items):
 x=i%cols*120;y=i//cols*232;im.paste(Image.open(d/name).convert('RGB').resize((120,213)),(x,y+19));dd.text((x+2,y+3),f'f{int(Path(name).stem):03d}',fill='black')
im.save(P/f'E002_Recovery_{seg}_{a:04d}-{b:04d}_Sheet.jpg',quality=89)
