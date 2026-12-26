"""Execute only trusted local specifications. No render commands exposed by MCP."""
import json,pathlib,argparse
from runtime import Runtime

def compile_shots(spec):
 tasks={}
 for shot in spec['shots']:
  t=shot.copy();n=t.pop('id')
  if n in tasks:raise ValueError('duplicate shot')
  t['inputs']=list(dict.fromkeys(spec.get('common_inputs',[])+t.get('inputs',[])))
  t.setdefault('deps',[]);t.setdefault('timeout',3600)
  tasks[n]=t
 return {'tasks':tasks,'environment':spec['renderer_identity']}

def main():
 p=argparse.ArgumentParser();p.add_argument('spec');p.add_argument('--target',action='append')
 p.add_argument('--cold',action='store_true');p.add_argument('--workers',type=int)
 a=p.parse_args();f=pathlib.Path(a.spec).resolve();r=Runtime(f.parent/'.codezero-runtime.sqlite')
 print(json.dumps(r.execute(compile_shots(json.loads(f.read_text())),f.parent,workers=a.workers,cold=a.cold,targets=a.target)))
if __name__=='__main__':main()
