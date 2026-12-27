"""Compact companion to the complete offline metrics report."""
from pathlib import Path
import json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
m=json.loads(Path('evidence/medians.json').read_text())
fig=plt.figure(figsize=(8.4,11),dpi=145,facecolor='#f6f5ee')
a=fig.add_axes([0,0,1,1]);a.set_xlim(0,840);a.set_ylim(1100,0);a.axis('off')
gray='#5a6a71';ink='#112f35';ori='#6676a2';new='#00765f'
def text(x,y,v,size=12,color=ink,weight=450,align='left'):
    a.text(x,y,v,va='center',ha=align,fontfamily='DejaVu Sans',fontsize=size,color=color,fontweight=weight)
def rec(x,y,w,h,c):a.add_patch(Rectangle((x,y),w,h,color=c,lw=0))
rec(0,0,840,172,ink)
text(42,33,'ARKIES     /     E002     /     CODE_ZERO V6',11,'#a5e5ce',690)
text(40,81,'How long did each edit take?',25,'white',730)
text(42,133,'Wall time in seconds   •   Matching video and audio in all 17 pairs',12,'#edf5f3')
rec(42,199,19,11,ori);text(70,205,'Original E002 scripts',12,ink,590)
rec(321,199,19,11,new);text(349,205,'V6',12,ink,590)
text(794,205,'Lower time is better',11,gray,450,'right')
def group(label,summary,top,title,note,format_digits):
    text(42,top,title,16,ink,730);text(42,top+31,note,11,gray)
    cases=summary['cases']
    greatest=max(v[k]['wall_s'] for v in cases.values() for k in ('original','v6'))
    for i,(name,d) in enumerate(cases.items()):
        y=top+80+i*76
        text(42,y,label[name],12,ink,620)
        text(795,y,str(f"{d['speedup']:.2f}×"),14,'#a5442b' if d['speedup']<1 else ink,650,'right')
        for j,(k,c) in enumerate([('original',ori),('v6',new)]):
            t=d[k]['wall_s'];bar=y-15+j*22
            rec(201,bar,374,11,'#e3e8e3');rec(201,bar,t/greatest*374,11,c)
            text(670,bar+5.5,f'{t:.{format_digits}f}',11,ink,500,'right')
        if i<len(cases)-1:rec(42,y+37,753,1,'#dadfd9')
group({'unchanged':'Unchanged','caption_only':'Caption edit'},m['review'],260,'Full review  /  480 frames','One run per edit with all frames already rendered. The original scripts revisit each frame.',3)
rec(42,468,753,2,'#afc5bd')
group({'clean':'Cold start','unchanged':'Unchanged','one_shot':'One camera','shared_rig':'Shared rig','caption_only':'Caption edit'},m['paired'],509,'Two camera cuts  /  2 frames','Medians of three pairs per case. Each group of bars above and below has its own scale.',3)
rec(42,952,753,2,'#afc5bd')
text(42,990,f"Mixed two-frame workload   {m['paired']['ratio']:.2f}× faster overall",15,ink,700)
text(42,1028,'Cold rendering was slightly slower. The largest gains came from reusing verified frames.',11,gray)
text(42,1063,'Blender 4.3.2    •    CPU    •    180 × 320 native    •    4 samples    •    24 fps    •    27 Dec 2026',10,gray)
fig.savefig(sys.argv[1],dpi=145)
