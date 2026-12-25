"""Fetch exact CC0 MakeHuman assets for the original CodeZero draft builders.
No MakeHuman program code is imported. Never overwrite a mismatched asset.
"""
from pathlib import Path
import argparse, hashlib, json, urllib.request
root=Path(__file__).resolve().parent
manifest=json.loads((root/'assets_manifest.json').read_text())
p=argparse.ArgumentParser();p.add_argument('identity',choices=manifest['identities']);args=p.parse_args()
for spec in manifest['identities'][args.identity]['assets']:
    dst=root/args.identity/spec['path']; dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():
        if hashlib.sha256(dst.read_bytes()).hexdigest()!=spec['sha256']:raise ValueError(f'Existing asset hash mismatch: {dst.name}')
        continue
    url=f"https://raw.githubusercontent.com/makehumancommunity/makehuman/{manifest['commit']}/{spec['upstream_path']}"
    with urllib.request.urlopen(url,timeout=60) as response: data=response.read()
    if hashlib.sha256(data).hexdigest()!=spec['sha256']:raise ValueError(f'Upstream asset hash mismatch: {dst.name}')
    dst.write_bytes(data);print('Verified',dst.name)
