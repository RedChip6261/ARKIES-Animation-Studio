from pathlib import Path
import json,hashlib,shutil
from PIL import Image,ImageStat
b=Path(__file__).resolve().parents[1];p=b/'qa';m=p/'three_geometry';m.mkdir(exist_ok=True);g=p/'all_family_png';g.mkdir(exist_ok=True)
h=hashlib.sha256((b/'source/render_family.py').read_bytes()).hexdigest()
rows=[];pixels=set()
for q in sorted((b/'families').glob('*/QA.json')):
 d=json.loads(q.read_text());fam=q.parent.name;r=q.parent/'Hero.png'
 if d['renderer_sha256']!=h or d['actual_render_sha256']!=hashlib.sha256(r.read_bytes()).hexdigest():continue
 i=Image.open(r).convert('RGB');i.load();assert i.size==(540,334);assert max(ImageStat.Stat(i).stddev)>6
 s=hashlib.sha256(i.tobytes()).hexdigest();assert s not in pixels;pixels.add(s)
 shutil.copyfile(q.parent/'ThreeMesh.json',m/(fam+'.json'));shutil.copyfile(r,g/('family_'+fam+'.png'))
 rows.append(f'family_{fam} draft 540 334\n')
(p/'family_expected.tsv').write_text(''.join(rows));print(len(rows))
