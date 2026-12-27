"""Final picture pickup pass. The media-only title is a separate dependency."""
from pathlib import Path
import json,sys
import edit
from measure import execute
def amend():
 edit.delivery()
 src=json.loads(Path('episode_spec.json').read_text())
 changes={'first19':'question','third05':'boil','third16':'pulse'}
 blocks=[]
 for t in src['shots']:
  key=t['id']
  if key in changes:
   name=changes[key]
   t.update(id=name,outputs=['frames/'+name])
   t['argv'][2]='inserts'
   t['inputs']+=['src/inserts.py','src/bridge.py','src/first.py','src/third.py']
   t['inputs']=list(dict.fromkeys(t['inputs']))
  if t.get('frames'):
   blocks.append([t['id'],t['frames'][0],t['frames'][-1]])
  if key=='encode':
   t['deps']=[changes.get(k,k) for k in t['deps']]
   t['inputs']=['src/title_encode.py','assets/title.ass','build/locked.json','assets/fonts/NotoSansTelugu-Regular.ttf']
   t['argv'][1]='src/title_encode.py'
 assert ['question',928,985] in blocks and ['boil',2673,2716] in blocks and ['pulse',3501,3600] in blocks
 Path('build/locked.json').write_text(json.dumps(blocks,indent=1))
 Path('review_spec.json').write_text(json.dumps(src,indent=1))
if __name__=='__main__':
 amend()
 a=execute('pickup',spec='review_spec.json');b=execute('pickup_repeat',spec='review_spec.json')
 assert a['sha256']==b['sha256'] and b['executed']==0
