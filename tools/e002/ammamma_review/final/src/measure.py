"""Create a compact, offline comparison chart from saved Code_Zero V6 task receipts."""
from pathlib import Path
from html import escape
import json
def read(k):return json.loads(Path('work',k+'.json').read_text())
source=[read('run'),read('repeat')]
def task(k):return [sum(t.get(k,0) for t in s['tasks'].values())for s in source]
def metric(k):return [s[k]for s in source]
def peak():return [max([t.get('peak_rss',0)for t in s['tasks'].values()])/(1024**2)for s in source]
metrics=[('Elapsed time','seconds',metric('seconds')),('Frames drawn','frames',task('rendered')),('Tasks run','tasks',metric('executed')),('Cache hits','tasks',metric('hits')),('Frames reused','frames',task('reused')),('Hash reads','reads',metric('hash_reads')),('Busiest child process','MiB peak RSS',peak()),('Workers configured','workers',metric('workers'))]
w,h=1160,974
paper='#FCF8EE';fg='#153C35';muted='#525E58';color=['#1B7060','#B04A38']
v=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 974" width="1160" height="974" role="img" aria-label="Ammamma render and cache check"><rect width="100%" height="100%" fill="'+paper+'"/>']
def label(x,y,t,sz=17,c=fg,wt=400,anchor='start',font='Arial, sans-serif'):
 v.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}" font-family="{font}" font-weight="{wt}" text-anchor="{anchor}">{escape(str(t))}</text>')
def box(x,y,w,h,c,r=1):v.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
label(54,50,'ARKIES     /     CHARACTER STUDIES                                          CODE_ZERO  V6',16,fg,700)
label(52,106,'Ammamma   /   Render and cache check',38,fg,700,font='Georgia, serif')
label(54,144,'348 frames    ·    1080 × 1920    ·    24 fps    ·    Nine picture blocks and one encode',20,muted)
for j,txt in enumerate(['First render','Unchanged repeat']):
 x=54+j*235;box(x,176,20,15,color[j]);label(x+32,190,txt,18,fg,700)
box(54,217,1052,2,'#C7C3B4')
for k,(name,unit,values)in enumerate(metrics):
 row,col=divmod(k,2);x=54+col*546;y=265+row*142
 label(x,y,name,20,fg,700);label(x+492,y,unit,16,muted,400,'end')
 for j,f in enumerate(values):
  value=f'{f:,.2f}' if isinstance(f,float)else f'{f:,}'
  if k==6 and not f:value='No child'
  yy=y+20+30*j
  box(x,yy,369,16,'#EAE4D7',2)
  if f:box(x,yy,369*f/max(values),16,color[j],2)
  label(x+491,yy+15,value,17,color[j],700,'end')
box(54,809,1052,2,'#C7C3B4')
label(54,853,'The repeat checks unchanged files and skips all ten tasks. It measures cache reuse only.',19,fg,700)
label(54,887,'Each pair uses its own zero-based scale. Child memory is the largest reported process value.',17,muted)
label(54,914,'Timings exclude asset preparation, Blender evaluation and independent quality checks.',17,muted)
label(54,941,'The renderer did not measure energy use, GPU time, cloud tokens or total machine memory.',17,muted)
Path('work/performance.svg').write_text('\n'.join(v)+'</svg>')
