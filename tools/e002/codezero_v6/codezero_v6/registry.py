"""Compile the 108 authored scripts without assuming asset readiness or casting from voice alone."""
import sys,json,hashlib,zipfile
from pathlib import Path
from collections import defaultdict,Counter
def h(b):return hashlib.sha256(b).hexdigest()
def grid(f):return (f*4+2)//5
def build(scripts,records):
 records=Path(records)
 cast=json.loads((records/'CHARACTER_BIBLE.json').read_text())['characters']
 ledger=json.loads((records/'story/continuity.json').read_text())['events']
 conflicts=json.loads((records/'story/conflicts.json').read_text())
 events=defaultdict(list)
 for e in ledger:events[e['shot']].append(e)
 by_speaker=defaultdict(list)
 for c in cast:
  for name in (c.get('speaker') or {}).get('labels_te',[]):by_speaker[name].append(c['id'])
 z=zipfile.ZipFile(scripts) if str(scripts).endswith('.zip') else None
 out=Path('registry');out.mkdir(exist_ok=True);counts=Counter();episodes={};rows=[]
 for n in range(1,109):
  filename=f'episode_{n:03d}.json'
  data=z.read('episodes/'+filename) if z else (Path(scripts)/filename).read_bytes()
  src=json.loads(data);e=src['episode'];eid=f'E{n:03d}';cursor=0
  assert e['number']==n and e['fps']==30 and e['duration_frames']==4500
  if n==2:assert src==json.loads(Path('story/original/episode_002.json').read_text())
  episodes[eid]=dict(episode=n,title=e['title'],te=e['title_te'],arc=e['arc'],sha256=h(data),continuity=e['continuity'],native_frames=3600)
  counts['episodes']+=1
  for s in e['scenes']:
   counts['scenes']+=1
   for t in s['shots']:
    start,end=map(grid,(t['start_frame'],t['end_frame']))
    assert start==cursor and end>start,t['id']
    cursor=end;counts['beats']+=1
    cues=[]
    for j,q in enumerate(t['dialogue'],1):
     speaker=q['speaker_te'];counts['cues']+=1
     cues.append(dict(id=t['id']+f'_D{j}',speaker=speaker,voice_candidates=by_speaker[speaker],line=q['text_te'],planned=[grid(q['start_frame']),grid(q['end_frame'])]))
    row=dict(id=t['id'],episode=eid,scene=s['scene'],frames=[start,end],set=s['location'],blocking=t['action'],camera=t['camera'],audio=t['audio'],dialogue=cues,continuity=events[t['id']],source='story/original/'+filename,on_camera=None,assets=None,approval='unverified',renders=[])
    if eid=='E002':
     clips={'E002_S1_B1':['opening'],'E002_S1_B2':['pour','thread'],'E002_S2_B3':['cup']}
     row['renders']=clips.get(t['id'],[])
     if row['renders']:row.update(on_camera=['lakshmi','krishna'],assets=['cfg/'+c+'_assets.json' for c in row['renders']],approval='excerpt pending review')
     if t['id']=='E002_S1_B2':row['conflict']='RIGHT wrist. D03 left recording excluded.'
     if t['id']=='E002_S2_B1':row['continuity_note']='Father portrait and lamp. Separate native scene 2 candidate, outside review excerpts.'
    rows.append(row)
  assert cursor==3600
 counts['cast_entries']=len(cast)
 assert len({r['id'] for r in rows})==len(rows)==972
 (out/'shots.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
 (out/'series.json').write_text(json.dumps(dict(counts=counts,intervals='zero-based, end-exclusive 24 fps. Dialogue is planning time until measured PCM overrides.',episodes=episodes,cast={c['id']:{'name':c['name'],'kind':c['kind']} for c in cast},conflicts=conflicts),indent=2,ensure_ascii=False))
 print(json.dumps(counts))
if __name__=='__main__':build(*sys.argv[1:])
