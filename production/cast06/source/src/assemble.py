"""Assemble native performance renders into one vertical 24 fps review with chapters."""
from pathlib import Path
import os, subprocess,sys,hashlib,json
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]
roles=(root/'src/render_movie.sh').read_text().split('roles=(')[1].split(')')[0].split()
titles={'lakshmi':'Ammamma Lakshmi','dronavarma':'Acharya Dronavarma','tata':'Tata Rudrayya','karthik_follower':'Karthik’s Follower','family_a':'Family A  ·  Woman','family_b':'Family B  ·  Man','family_c':'Family C  ·  Elder','family_d':'Family D  ·  Child'}
def name(r):return titles.get(r,r.replace('_',' ').title())
def main():
 out=Path(sys.argv[1]).absolute() if len(sys.argv)>1 else root/'ARKIES_Cast_Motion.mp4'
 crf=sys.argv[2] if len(sys.argv)>2 else '22'
 os.chdir(root)
 folder=Path('segments');folder.mkdir(exist_ok=True)
 ff=['ffmpeg','-v','error','-nostdin','-y']
 def key(text,fs,x,y,c,style='Sans-Bold'):
  return f"drawtext=fontfile=/usr/share/fonts/truetype/noto/Noto{style}.ttf:text='{text}':fontsize={fs}:fontcolor=0x{c}:x={x}:y={y}"
 def part(r):
  i=roles.index(r)
  filt=','.join(['pad=432:768:0:0:color=0x191927',
   'drawbox=y=682:width=iw:height=2:color=0xDEA45A:t=fill',
   key('A R K I E S    /    A D R I S H Y A   A G N I',10,20,698,'EDB768'),
   key(name(r),24,19,719,'FFF0D7','Serif-Bold'),
   key('%02d / %02d'%(i+1,len(roles)),13,'w-tw-19',730,'E7C899')])
  files=[Path('frames')/f'{r}_{j:03}.ppm' for j in range(48)]
  assert all(p.stat().st_size==883887 for p in files),r
  subprocess.run(ff+['-threads','1','-framerate','24','-i',f'frames/{r}_%03d.ppm','-frames:v','48','-vf',filt,'-an','-c:v','libx264','-preset','medium','-pix_fmt','yuv420p','-crf',crf,'-g','48','-threads','2',str(folder/(r+'.mp4'))],check=True)
  print(r,flush=True)
 with ThreadPoolExecutor(int(os.environ.get('JOBS','3'))) as pool:list(pool.map(part,roles))
 (folder/'segments.txt').write_text(''.join(f"file '{r}.mp4'\n" for r in roles))
 (folder/'meta.txt').write_text(';FFMETADATA1\ntitle=Adrishya Agni | Cast in motion\nartist=ARKIES Animation Studio\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={i*2000}\nEND={(i+1)*2000}\ntitle={name(r)}\n' for i,r in enumerate(roles)))
 subprocess.run(ff+['-f','concat','-safe','0','-i','segments/segments.txt','-i','segments/meta.txt','-map','0:v:0','-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(out)],check=True)
 print(out.stat().st_size)
if __name__=='__main__':main()
