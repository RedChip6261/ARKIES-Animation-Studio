"""Review the delivered cut against the saved 20s benchmark. Reuse the V6 receipts."""
import json,hashlib,re,os,subprocess,zipfile,sys,math
import numpy as np
from pathlib import Path as P
def read(n):return json.loads(P('qa/'+n+'.json').read_text())
def store(n,d):P('qa/'+n+'.json').write_text(json.dumps(d,indent=1,ensure_ascii=False))
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def compare():
 paths=['../sources/E002_Ammamma_20s.mp4','build/E002_480p_Review.mp4']
 assert sha(paths[0])=='cb30e9a8de0bc7ba7d2d07c4d7dd0258e6c1d7fbb49ae09fca16c2a4dc3e5126'
 # Samples start eight frames after each cut. Exclude title and caption area.
 samples=[(i,j) for st,et,d in [(42,234,0),(417,489,192),(558,654,264),(867,987,360)] for i,j in zip(range(d+8,d+et-st,24),range(st+8,et,24))]
 images=[]
 for n,path in enumerate(paths):
  expr='+'.join('eq(n\\,'+str(x[n])+')' for x in samples)
  vf='select='+expr+',crop=480:590:0:0,scale=240:295:flags=area,format=gray'
  a=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',path,'-vf',vf,'-frames:v',str(len(samples)),'-fps_mode','passthrough','-an','-f','rawvideo','-'])
  images.append(np.frombuffer(a,np.uint8).reshape(len(samples),-1).astype(float))
 rows=[dict(sample_frame=i+1,episode_frame=j+1,gray_correlation=round(float(np.corrcoef(x,y)[0,1]),6),mean_abs_error=round(float(np.abs(x-y).mean()),4))for (i,j),x,y in zip(samples,*images)]
 store('benchmark_match',dict(luma_crop='upper 590 rows, area sampled at 240x295',compared=rows))
 print('matched frames',len(rows),min(r['gray_correlation'] for r in rows))
def captions():
 def parse(tc):
  h,m,s,f=map(int,re.split(r'[:,]',tc));return 3600*h+60*m+s+f/1000
 def text(s):return ' '.join(s.split())
 srt=P('build/te.srt').read_text().strip().split('\n\n')
 matches=[]
 assert len(srt)==len(read('voices'))==16
 for a,b in zip(srt,read('voices')):
  n,stamp,words=a.split('\n',2);start,end=map(parse,stamp.split(' --> '))
  diff=max(abs(start-b['start']/48000),abs(end-b['end']/48000))
  matches.append(dict(cue=b['cue'],matched_words=text(b['line'])==text(words),start=start,end=end,max_offset_ms=round(1e3*diff,5)))
 assert all(q['matched_words']and q['max_offset_ms']<=.5 for q in matches)
 store('captions',dict(pairs=matches,source='cue text and dry PCM timing',D03_included=False))
def charts():
 a,b=read('render_resources'),read('repeat_resources')
 assert a['sha256']==b['sha256'] and b['hits']==56 and b['executed']==0
 card=[('wall','Elapsed time','s',1),('cpu','Total CPU','s',1),('user','User CPU','s',1),('system','Kernel CPU','s',1),('rss_KiB','Peak process RSS','MiB',1/1024),('minor_faults','Minor page faults','',1),('major_faults','Major page faults','',1),('input_blocks','Input blocks','',1),('output_blocks','Output blocks','',1),('voluntary_switches','Voluntary switches','',1),('involuntary_switches','Involuntary switches','',1),('hash_reads','Hash reads','',1),('hits','Task cache hits','',1),('executed','Tasks run','',1),('rendered','Frames drawn','',1),('reused','Verified frame reuses','',1)]
 from html import escape
 svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1340" viewBox="0 0 1000 1340" role="img" aria-label="Episode two render and cache comparison">','<rect width="100%" height="100%" fill="#fbfaf5"/>','<g font-family="DejaVu Sans, sans-serif">']
 def txt(x,y,t,size=17,c='#202d32',w=400,anchor='start'):
  svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{w}" text-anchor="{anchor}">{escape(t)}</text>')
 def rect(x,y,w,h,f,r=2):
  svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}"/>')
 teal='#136950';brown='#ae4e24'
 txt(40,47,'ARKIES    /    E002    /    THE BLACK THREAD',16,teal,700)
 txt(40,98,'Rendering the 55 shots and reusing them',36,w=700)
 txt(40,134,f'The unchanged build took {b["wall"]:.2f} s. Both passes returned the same movie.',20)
 for x,c,t in [(40,brown,'First picture render and encode'),(520,teal,'Unchanged repeat with V6')]:
  rect(x,161,20,14,c);txt(x+32,175,t,18,c,700)
 for n,(key,name,unit,m) in enumerate(card):
  x=36+(n%2)*467;y=203+n//2*121
  rect(x,y,452,111,'#efefe8',8);txt(x+16,y+28,name,18,w=700)
  vals=[r[key]*m for r in (a,b)]
  for i,(v,c) in enumerate(zip(vals,(brown,teal))):
   top=y+43+30*i;rect(x+16,top,268,14,'#dedfd9')
   if v:rect(x+16,top,max(.5,268*v/max(vals)),14,c)
   val=f'{v:,.3f}' if unit else f'{v:,}'
   txt(x+435,top+13,(val+' '+unit).strip(),15,c,700,'end')
 txt(40,1204,'The first pass sums V6 picture and encode jobs. Later stages can verify and reuse earlier shots.',16)
 txt(40,1230,'Each pair has its own scale. Peak RSS is the highest process figure reported by wait4.',16)
 txt(40,1256,'These runs exclude Blender pose evaluation, waiting for input, audio preparation, QA and transfer.',16)
 txt(40,1282,'Cache hits measure unchanged work. This comparison cannot establish 3× faster animation of a new scene.',16)
 txt(40,1308,'Both passes use the same approved character and the same sound mix. The movie hashes match.',16)
 P('qa/performance.svg').write_text(''.join(svg+['</g></svg>']))
def report():
 from xml.etree import ElementTree as ET
 captions();charts();ET.parse('qa/performance.svg')
 m,s,a=read('movie'),read('source'),read('audio')
 assert m['decoded_video_frames']==s['count']==m['unique_pts']==3600 and s['shots']==55
 assert len(a['cues'])==16 and all(q['lag_samples']==0 for q in a['cues'])
 assert a['clipped']==0 and a['silent_D03_dry']
 assert m['sha256']==read('repeat_resources')['sha256']
 stats=dict(format='H.264 480x854 24p / AAC Telugu mono 48 kHz',movie_sha256=m['sha256'],shots=s['shots'],frames=s['count'],same_frames=m['same_luma_as_prior'],spoken_cues=len(a['cues']),dry_dialogue_D03='omitted',caption_pairs=16,cut='480p review',cache_match=True)
 store('checks',stats);print(stats)
if __name__=='__main__':
 for name in sys.argv[1:]:{'report':report,'compare':compare,'captions':captions}[name]()
