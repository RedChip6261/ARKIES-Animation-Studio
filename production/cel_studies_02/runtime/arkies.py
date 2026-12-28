"""Compile trusted, explicit shot specifications into V6 tasks."""
import json, pathlib, argparse
from engine import run

def compile_shots(spec):
 tasks={}
 for shot in spec['shots']:
  name=shot['id']
  if name in tasks: raise ValueError('duplicate shot')
  tasks[name]={'argv':shot['argv'],'inputs':list(dict.fromkeys(spec['common_inputs']+shot['inputs'])),'outputs':shot['outputs'],'deps':shot.get('deps',[]),'timeout':shot.get('timeout',1800)}
 return {'tasks':tasks,'environment':spec['renderer_identity']}

def main():
 p=argparse.ArgumentParser();p.add_argument('spec');p.add_argument('--target',action='append');p.add_argument('--cold',action='store_true');p.add_argument('--workers',type=int,default=1);a=p.parse_args();f=pathlib.Path(a.spec).resolve();print(json.dumps(run(compile_shots(json.loads(f.read_text())),f.parent,a.cold,a.target,a.workers)))
if __name__=='__main__':main()
