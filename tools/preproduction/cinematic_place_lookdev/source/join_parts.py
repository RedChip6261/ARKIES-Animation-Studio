"""Reconstruct archive parts and verify exact checksums before opening."""
import hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[1]);manifest=json.loads(p.read_text())
for item in manifest:
 out=p.parent/item['file']
 if len(item['parts'])==1 and item['parts'][0]['name']==out.name:
  assert hashlib.sha256(out.read_bytes()).hexdigest()==item['sha256'],out.name
  print('Verified',out.name);continue
 tmp=out.with_name(out.name+'.rebuilding')
 sha=hashlib.sha256();size=0
 with tmp.open('wb') as dest:
  for part in item['parts']:
   q=p.parent/part['name'];b=q.read_bytes()
   assert len(b)==part['bytes'] and hashlib.sha256(b).hexdigest()==part['sha256'],q.name
   dest.write(b);sha.update(b);size+=len(b)
 assert size==item['bytes'] and sha.hexdigest()==item['sha256'],out.name
 tmp.replace(out);print('Verified',out.name)
