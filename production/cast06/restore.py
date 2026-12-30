"""Restore the Cast06 review checkpoint with Python 3. No extra packages needed."""
from pathlib import Path
import argparse, hashlib, json, shutil, zipfile
root=Path(__file__).resolve().parent
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(2**20), b''):
            h.update(b)
    return h.hexdigest()
def restore(out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise SystemExit("Choose an empty output directory.")
    for line in (root/'SHA256SUMS').read_text().splitlines():
        key, filename=line.split('  ',1)
        src=root/filename
        if src.suffix=='.zip':
            path=out/src.name
            parts=sorted(src.parent.glob(src.name+'.part-*'))
            with path.open('xb') as dst:
                for p in parts:
                    with p.open('rb') as f:
                        shutil.copyfileobj(f,dst)
        else:
            path=src
        if sha(path)!=key:
            raise SystemExit(f"Missing data or checksum mismatch for {path}.")
        print("Verified",path.name)
        if src.suffix=='.zip':
            with zipfile.ZipFile(path) as z:
                for item in z.namelist():
                    if not item.startswith('ARKIES_Cast06/') or '..' in Path(item).parts:
                        raise ValueError(item)
                z.extractall(out)
    tree=out/'ARKIES_Cast06'
    files={}
    for group in (1,2,3):
        files.update(json.loads((tree/f'CHECKSUMS_{group}.json').read_text()))
    for name,digest in files.items():
        if sha(tree/name)!=digest:
            raise SystemExit(f"Restored file failed verification: {name}")
    print(f"Verified {len(files)} files plus three manifests in {tree}.")
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('out',nargs='?',type=Path,default=Path('cast06-restored'))
    restore(args.parse_args().out)
