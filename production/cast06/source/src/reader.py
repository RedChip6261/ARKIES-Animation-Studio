from assemble import name,roles,root
from pathlib import Path
import os,sys,base64,json,hashlib
os.chdir(root)
def url(p):
 p=Path(p);return 'data:image/'+('webp' if p.suffix=='.webp' else 'jpeg')+';base64,'+base64.b64encode(p.read_bytes()).decode()
notes={k:v for k,*v in [l.split('|') for l in Path('src/character_notes.txt').read_text().splitlines()]}
data=[]
for i,r in enumerate(roles,1):
 path=Path('qa')/(r+'.json')
 q=json.loads(path.read_text()) if path.is_file() else None
 paths=[Path(f'cache/views/{r}/{j:03d}.webp') for j in range(24)]
 if not all(p.is_file() for p in paths) and '--partial' in sys.argv:continue
 assert len(set(hashlib.sha256(p.read_bytes()).hexdigest() for p in paths))==24,r
 views=[url(p) for p in paths]
 group,colors,head,dress=notes[r]
 def card(n):return url(f'plates/{n}-{i:02}.jpg')
 data.append(dict(title=name(r),group=group,views=views,face=url('art/'+r+'_face.jpg'),source=card('front'),head=card('expression'),back=card('back'),previous=url('before/'+r+'_face.jpg'),note=dress,faceNotes=head,colors=colors.split(),spec=(f"{q['height']*100:.0f} cm   ·   {q['bones']} bones" if q else 'Original rig   ·   47 controls')))
out=Path('test/partial.html') if '--partial' in sys.argv else Path('output/Adrishya_Agni_Model_Review.html')
if '--partial' not in sys.argv:assert len(data)==38
out.write_text(Path('src/reader.html').read_text().replace('/* CAST_DATA */',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
print(len(data),'actors',out.stat().st_size)
