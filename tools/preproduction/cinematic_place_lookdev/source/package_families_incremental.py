"""Create durable deterministic five-family archives as they finish, preserving exact render and blend bytes."""
from pathlib import Path
import hashlib,json,zipfile,os
B=Path(__file__).resolve().parents[1]
out=B/'delivery/family_batches'; out.mkdir(exist_ok=True)
m=B.parent/'places_recovery/generated/metadata'
renderer=hashlib.sha256((B/'source/render_family.py').read_bytes()).hexdigest()
keys=(B/'qa/family_order.txt').read_text().split()
assert len(keys)==70 and len(set(keys))==70
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def add(z,p,arc):
    zi=zipfile.ZipInfo(arc,date_time=(2026,12,27,0,0,0))
    zi.external_attr=0o100644<<16
    z.writestr(zi,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
manifest=[]
for i in range(0,len(keys),5):
    batch=i//5+1; ids=keys[i:i+5]; data=[]
    if batch>int(os.environ.get("MAX_FAMILY_BATCH",14)):break
    for fam in ids:
        f=B/'families'/fam
        if not all((f/n).exists() for n in ['QA.json','Hero.png','Family.blend','ThreeMesh.json']):break
        q=json.loads((f/'QA.json').read_text())
        if q['renderer_sha256']!=renderer or q['actual_render_sha256']!=sha(f/'Hero.png'):break
        data.append((fam,q['representative_occurrence'],f))
    if len(data)!=len(ids):continue
    name=f'ARKIES_FamilyBatch_{batch:02d}.zip'
    p=out/name
    inputs={fam:{n:sha(f/n) for n in ['QA.json','Hero.png','Family.blend','ThreeMesh.json']} for fam,occ,f in data}
    qfile=out/(name+'.json')
    if qfile.exists() and p.exists() and json.loads(qfile.read_text()).get('input_sha256')==inputs:
        rec=json.loads(qfile.read_text())
        if all((out/r['name']).exists() and sha(out/r['name'])==r['sha256'] for r in rec['parts']):
            manifest.append(rec);continue
    with zipfile.ZipFile(p,'w') as z:
        for fam,occ,f in data:
            for n in ['QA.json','Hero.png','Family.blend','ThreeMesh.json']:add(z,f/n,f'{fam}/{n}')
            add(z,m/(occ+'_Place.json'),f'{fam}/Exact_place_metadata.json')
    assert zipfile.ZipFile(p).testzip() is None
    parts=[]
    if p.stat().st_size<4*1024*1024:
        parts=[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}]
    else:
        with p.open('rb') as r:
            k=1
            while (b:=r.read(4*1024*1024)):
                q=p.with_name(p.name+f'.part{k:02d}');q.write_bytes(b)
                parts.append({'name':q.name,'bytes':len(b),'sha256':sha(q)});k+=1
    rec={'batch':batch,'families':ids,'file':name,'bytes':p.stat().st_size,'sha256':sha(p),'parts':parts,'input_sha256':inputs}
    qfile.write_text(json.dumps(rec,indent=2))
    manifest.append(rec)
    print('PACKED',batch,len(parts),p.stat().st_size)
(out/'FAMILY_BATCHES_SHA256.json').write_text(json.dumps(manifest,indent=2))
print('BATCHES',len(manifest),'FAMILIES',sum(len(r['families']) for r in manifest))
