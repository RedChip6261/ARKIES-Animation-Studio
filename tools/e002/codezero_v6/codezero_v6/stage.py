"""Reconstitute only the native assets of the private review in a fresh checkout."""
from pathlib import Path
import zipfile,sys,json,hashlib,shutil
from engine import filehash
def install(zip_path):
 with zipfile.ZipFile(zip_path) as z:
  manifest=json.loads(z.read('manifest.json'))
  assert z.testzip() is None and set(z.namelist())==set(manifest['sha256'])|{'manifest.json'}
  for name,h in manifest['sha256'].items():
   dst=Path(name);assert dst.parts[0] in ['source','story','registry','evidence'] and '..' not in dst.parts
   raw=z.read(name);assert hashlib.sha256(raw).hexdigest()==h
   if dst.exists():
    if filehash(dst)!=h:raise RuntimeError('Refusing to replace '+name)
    continue
   dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
 for d in ['frames','build','cfg/fonts','logs','evidence','source']:Path(d).mkdir(parents=True,exist_ok=True)
 font=Path('/usr/share/fonts/truetype/noto/NotoSansTelugu-Regular.ttf')
 dst=Path('cfg/fonts',font.name)
 if not dst.exists():shutil.copyfile(font,dst)
 assert filehash(dst)==manifest['telugu_font_sha256']
 print('Verified native files',len(manifest['sha256']))
if __name__=='__main__':install(sys.argv[1])
