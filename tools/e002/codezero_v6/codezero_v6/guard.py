"""Replay the original filename guards for the exact ranges of the review."""
from pathlib import Path
import bpy,sys,json
spec=json.loads(Path('delivery_spec.json').read_text())
task=next(t for t in spec['shots'] if t['id']==sys.argv[-1])
config=json.loads(Path(task['argv'][-1]).read_text())
entry=Path(config['entry'])
head,body=entry.read_text().split('for f in frames:',1)
assert 'IEND' in body
env={'__file__':str(entry.resolve()),'d':Path(task['outputs'][0]),'frames':task['frames']}
if task['id']=='cup':sys.argv.append('--cup')
exec(head.split('\nd=P')[0],env)
exec('for f in frames:'+body,env)
