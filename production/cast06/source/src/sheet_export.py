"""Print one full-size individual colour plate for every role."""
from assemble import roles,root
from pathlib import Path
import subprocess,os
os.chdir(root)
subprocess.run(['pdftoppm','-scale-to','1960','-jpeg','-jpegopt','quality=93,optimize=y','output/Adrishya_Agni_Concept_Sheets.pdf','sheets/page'],check=True)
for i,r in enumerate(roles,1):
 page=Path('sheets')/f'page-{i:02d}.jpg';out=page.with_name(f'{i:02d}_{r}.jpg')
 assert page.stat().st_size>80000
 page.replace(out)
print(len(roles),'files ready')
