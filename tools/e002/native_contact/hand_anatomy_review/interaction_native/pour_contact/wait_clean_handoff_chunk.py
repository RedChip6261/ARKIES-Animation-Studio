import json,sys,time
from pathlib import Path
start,end=map(int,sys.argv[1:]);p=Path('handoff_all_final_qa.json')
while True:
 try:x=json.load(open(p));idx={r['frame']:r for r in x};
 except (OSError,ValueError):time.sleep(3);continue
 if end not in idx:time.sleep(3);continue
 bad=[f for f in range(start,end+1)if f not in idx or any(idx[f]['over'].values())or any(sum(v for k,v in q.items()if k!='gap_mm')for q in idx[f]['rings'])]
 if bad:print('NOT CLEAN',bad);sys.exit(2)
 print('CLEAN',start,end);sys.exit(0)
