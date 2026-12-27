"""Resolve this edit against the complete Code_Zero studio index and immutable sources."""
from pathlib import Path
import json,sys,os,hashlib,time,zipfile
home=Path.cwd();studio=(home/'../studio').resolve()
sys.path.insert(0,str(studio/'codezero_v6'))
from studio import lookup
from engine import filehash
def load(p):return json.loads(Path(p).read_text())
def main():
 series=load(studio/'registry/series.json')
 assert series['counts']==dict(episodes=108,scenes=324,beats=972,cues=1496,cast_entries=41)
 script=Path('../input/Adrishya_Agni_108_Episodes_2m30s_Production.zip')
 if script.exists():
  with zipfile.ZipFile(script) as z:
   for n in range(1,109):
    h=hashlib.sha256(z.read('episodes/episode_%03d.json'%n)).hexdigest()
    assert series['episodes']['E%03d'%n]['sha256']==h
 t=time.perf_counter()
 os.chdir(studio)
 try:
  rows=lookup([f'E002_S{i}_B{j}' for i in range(1,4)for j in range(1,4)])
 finally:os.chdir(home)
 elapsed=time.perf_counter()-t
 assert 'RIGHT wrist' in rows[1]['conflict']
 cuts=load('build/locked.json');result=[]
 for r in rows:
  a,b=r['frames']
  clips=[dict(shot=k,start=max(a+1,i),end=min(b,j)) for k,i,j in cuts if i<=b and j>a]
  assert sum(c['end']-c['start']+1 for c in clips)==b-a
  result.append(dict(beat=r['id'],coverage=clips))
 assert len(rows)==9 and len(cuts)==55 and sum(b-a+1 for x,a,b in cuts)==3600
 stats=dict(archive=series['counts'],original_scripts_compared=108 if script.exists() else None,registry_sha256=filehash(studio/'registry/shots.jsonl'),retrieved=len(rows),query_seconds=elapsed,full_bytes=(studio/'registry/shots.jsonl').stat().st_size,selected_bytes=sum(len(json.dumps(r,ensure_ascii=False).encode())for r in rows),review_frame_map=result)
 Path('qa/ledger.json').write_text(json.dumps(stats,indent=1))
 files=load('assets/index.json');files['response']='assets/response.blend';summary={}
 for name in ['arrival','opening','pour','thread','response','portrait','cup','longcup','stove']:
  valid=load(f'geo/{name}/valid.json');p=Path(files[name])
  assert not valid['changes'] and valid['source']==filehash(p),name
  summary[name]=dict(file=str(p),sha256=valid['source'],sampled=len(valid['frames']),seconds=valid['seconds'],topology_changes=len(valid['changes']))
 Path('qa/native.json').write_text(json.dumps(summary,indent=1))
 print('source matches',len(summary),'poses',sum(r['sampled']for r in summary.values()),'index bytes',stats['full_bytes'],stats['selected_bytes'],'108 original scripts checked',script.exists())
if __name__=='__main__':main()
