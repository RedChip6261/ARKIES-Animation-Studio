import json,glob,struct,hashlib,os,zipfile
from pathlib import Path
result={}
for f in sorted(Path('r2').glob('*.glb')):
 raw=f.read_bytes()
 magic,v,size,n,typ=struct.unpack_from('<4sIIII',raw)
 assert magic==b'glTF' and v==2 and len(raw)==size and typ==0x4E4F534A
 j=json.loads(raw[20:20+n])
 prim=[p['attributes'] for m in j['meshes'] for p in m['primitives']]
 assert j.get('skins') and any('JOINTS_0' in p and 'WEIGHTS_0' in p for p in prim)
 assert all('COLOR_0' in p for p in prim)
 assert all(b.get('byteOffset',0)+b['byteLength']<=j['buffers'][0]['byteLength'] for b in j['bufferViews'])
 result[f.stem]=dict(joints=len(j['skins'][0]['joints']),primitives=len(prim),weighted=sum('JOINTS_0' in p for p in prim),**{e:hashlib.sha256(f.with_suffix('.'+e).read_bytes()).hexdigest() for e in ['glb','blend','jpg']})
print(len(result))
assert len(result)==20
Path('checks.json').write_text(json.dumps(result,indent=2))
with zipfile.ZipFile('ARKIES_Cel02_GLB.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in ['checks.json','viewer.html']+sorted(glob.glob('r2/*.glb')):z.write(p)
with zipfile.ZipFile('ARKIES_Cel02_GLB.zip') as z:assert not z.testzip()
