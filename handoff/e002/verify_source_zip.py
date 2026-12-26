#!/usr/bin/env python3
"""Verify the exact authorized E002 source ZIP before using any native Blender input."""
import hashlib,json,sys,zipfile
from pathlib import Path
z=Path(sys.argv[1])
want='a8c0d2328401c7ffaae3cdfa7c7b8a3d5167647877bf0d1c213c682099ebf37f'
assert hashlib.sha256(z.read_bytes()).hexdigest()==want,'Wrong source package (SHA-256 mismatch)'
with zipfile.ZipFile(z) as f:
 assert f.testzip() is None,'ZIP CRC failed'
 m=json.loads(f.read('MANIFEST_SHA256.json'))
 for name,q in m.items():
  b=f.read(name);assert len(b)==q['size_bytes'] and hashlib.sha256(b).hexdigest()==q['sha256'],name
 print('VERIFIED',len(m),'exact source entries; read README before rendering')
