from pathlib import Path
import sys,json,base64,re,io,hashlib
from PIL import Image
p=Path(sys.argv[1]);s=p.read_text();data=json.loads(s.split('const cast=')[1].split(';\nconst by=')[0])
assert len(data)==38
n=0
for i,d in enumerate(data):
 assert len(d['views'])==24 and len(set(d['views']))==24
 assert (d['previous']==d['face'])==(i<3), d['title']
 for uri in d['views']+[d[k] for k in ('face','head','source','back','previous')]:
  b=base64.b64decode(uri.split(',')[1],validate=True)
  with Image.open(io.BytesIO(b)) as im:
   im.load();assert im.width>=265 and im.height>=400
  n+=1
print(n,'decoded images')
