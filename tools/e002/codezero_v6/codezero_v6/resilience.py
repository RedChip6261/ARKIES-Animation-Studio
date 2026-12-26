"""Crash, publication, stale data, timing, dependency and failure tests."""
import tempfile,sys,os,json,sqlite3,copy,hashlib
from pathlib import Path
from engine import run
from runtime import Runtime
def test():
 passed=[]
 with tempfile.TemporaryDirectory() as t:
  root=Path(t);p=root/'toy.py'
  p.write_text("""import sys,hashlib,json
from PIL import Image
from pathlib import Path
out=Path(sys.argv[1])
for i in map(int,sys.argv[2].split(',')):
 if i==2 and Path('fail').exists():raise SystemExit(7)
 if i==2 and Path('skip').exists():continue
 q=out/f'{i:04d}.png'; Image.new('RGB',(9,16),(i,70,140)).save(q)
 q.with_suffix('.ok').write_text(json.dumps({'sha256':hashlib.sha256(q.read_bytes()).hexdigest()}))
""")
  rig=root/'rig';rig.write_text('a')
  tasks={k:dict(inputs=['rig','toy.py'],frames=[1,2,3],size=[9,16],outputs=[k],argv=[sys.executable,'toy.py']) for k in ['a','b']}
  r=Runtime(root/'adaptive.sqlite');m={'tasks':tasks}
  def call(**kw):return r.execute(m,root,workers=1,**kw)
  assert call()['executed']==2
  assert call()['hits']==2;passed.append('warm')
  a=root/'a';prev=a.resolve()
  rig.write_text('b');(root/'fail').touch()
  try:call(targets=['a']);raise AssertionError
  except RuntimeError:pass
  assert a.resolve()==prev and len(list(a.glob('*.png')))==3
  (root/'fail').unlink();(root/'skip').touch()
  try:call(targets=['a']);raise AssertionError
  except FileNotFoundError:pass
  assert a.resolve()==prev
  (root/'skip').unlink()
  v=call();assert v['executed']==2 and v['tasks']['a']['resumed']==2 and v['tasks']['a']['rendered']==1
  passed+=['exit failure leaves old generation','missing frame rejected','partial resume','shared rig invalidation']
  (a/'0002.png').write_bytes(b'invalid')
  assert call()['tasks']['a']['rendered']==1;passed.append('one corrupt frame')
  with sqlite3.connect(root/'.codezero-v6/cache.sqlite') as c:c.execute("update cache set hashes='bad' where id='a'")
  assert call()['executed']==1;passed.append('broken SQLite receipt')
  tasks['a']['unresolved']=['missing file']
  for _ in range(2):assert call()['executed']==1
  passed.append('unresolved bypass')
  tasks['a'].pop('unresolved');tasks['a']['inputs'].append('timing')
  (root/'timing').write_text('1');call();(root/'timing').write_text('2')
  assert call()['executed']==1;passed.append('face timing')
  os.environ['UNRELATED_NOISE']='new'
  assert call()['hits']==2;passed.append('unrelated env')
  assert call(targets=['a'],cold=True)['tasks']['a']['rendered']==3
  passed.append('cold target')
  tasks['promo']={'inputs':['rig'],'outputs':['last.txt'],'builtin':'copy'}
  call(targets=['promo']);tasks['promo'].pop('builtin')
  tasks['promo']['argv']=[sys.executable,'-c','import sys;open(sys.argv[1],"w").write("truncated");sys.exit(2)','{out}']
  try:call(targets=['promo']);raise AssertionError
  except RuntimeError:pass
  assert (root/'last.txt').read_text()=='b';passed.append('prior export retained')
 return passed
if __name__=='__main__':print(json.dumps(test()))
