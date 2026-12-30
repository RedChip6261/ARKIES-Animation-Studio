"""Render 24 full mesh views per character. Encode these into a local review book."""
from assemble import name,roles,root
from concurrent.futures import ThreadPoolExecutor
import os,sys,subprocess
from pathlib import Path
os.chdir(root)
def spin(r):
 base=Path('cache/views')/r
 base.mkdir(parents=True,exist_ok=True)
 subprocess.run(['./cel',f'cache/{r}.arc',str(base)+'/','turn','390','708','0','1'],check=True)
 subprocess.run(['ffmpeg','-y','-nostdin','-v','error','-threads','1','-f','image2','-i',str(base)+'/%03d.ppm','-frames:v','24','-vf','scale=284:516:flags=lanczos','-c:v','libwebp','-quality','84','-compression_level','4','-start_number','0','-threads','1',str(base)+'/%03d.webp'],check=True)
 assert all((base/f'{j:03}.webp').stat().st_size>510 for j in range(24))
 for f in base.glob('*.ppm'):f.unlink()
 print(r,flush=True)
with ThreadPoolExecutor(int(os.environ.get('JOBS','2'))) as pool:
 list(pool.map(spin,sys.argv[1:] or roles))
