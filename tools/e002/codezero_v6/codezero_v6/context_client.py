"""No shell or renderer tools. Selective local JSON-RPC lookups."""
import sys,subprocess,json,os
from pathlib import Path
def query(paths,terms,limit):
 s=subprocess.Popen([sys.executable,'codezero_v6/server.py'],env=dict(os.environ,CODEZERO_DB='.codezero-runtime.sqlite'),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
 i=0
 def rpc(method,**args):
  nonlocal i
  i+=1
  print(json.dumps(dict(jsonrpc='2.0',method=method,id=i,params=args)),file=s.stdin,flush=True)
  r=json.loads(s.stdout.readline())
  if 'error' in r:raise ValueError(r['error'])
  return r['result']
 try:
  rpc('initialize',protocolVersion='2024-11-05')
  names=[t['name'] for t in rpc('tools/list')['tools']]
  assert set(names)=={'index','retrieve','batch'}
  for p in paths:rpc('tools/call',name='index',arguments={'path':str(p),'text':Path(p).read_text()})
  def ask():return json.loads(rpc('tools/call',name='batch',arguments={'queries':terms,'budget':limit})['content'][0]['text'])
  a=ask();assert ask()==a
  b=len(json.dumps(a,ensure_ascii=False).encode());assert b<=limit
  return {'tools':names,'indexed':len(paths),'queries':len(terms),'unique':len(set(terms)),'bytes':b,'budget':limit,'results':a}
 finally:s.stdin.close();s.wait()
if __name__=='__main__':
 print(json.dumps(query([*Path('codezero_v6').glob('*.py'),*map(Path,sys.argv[1:])],['execute','compile_shots','execute','D03','Krishna','atomic'],3000),ensure_ascii=False))
