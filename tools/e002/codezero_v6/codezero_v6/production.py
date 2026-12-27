"""Compile the four representative excerpts, preserving disjoint recovered ranges."""
from spec import render_node
from pathlib import Path
import json,subprocess,sys
from scan import h
def make():
 base={k:render_node(k) for k in ['opening','pour','thread','cup']}
 cfg=json.loads(Path('cfg/pour.json').read_text())
 cfg['source']='source/pour_contact.blend'
 path=Path('cfg/pour_contact.json')
 path.write_text(json.dumps(cfg,indent=2))
 qa=json.loads(Path('evidence/continuity/stream.json').read_text())
 assert len(qa['rows'])==36 and all(r['min_depth_mm']>0 and r['wall_pairs']==0 and r['surface_pairs'] for r in qa['rows'])
 assert h(cfg['source'])==qa['output_sha256']
 src='cfg/pour_contact_assets.json'
 if not Path(src).exists() or json.loads(Path(src).read_text())['hash']!=h(cfg['source']):
  subprocess.run(['blender','--factory-startup','-b','--disable-autoexec',cfg['source'],'-t','2','--python-exit-code','1','-P','codezero_v6/inspect_scene.py','--',src],check=True,stdout=subprocess.DEVNULL)
 shots=[base['opening']]
 for name,first,last in [('pour_pre',1,26),('pour_contact',27,62),('pour_post',63,96)]:
  t=dict(base['pour'],id=name,frames=list(range(first,last+1)),outputs=['frames/'+name])
  if name=='pour_contact':
   info=json.loads(Path(src).read_text())
   t['inputs']=[str(path),cfg['source'],cfg['entry'],'codezero_v6/native.py',src]+info['files']
   t['unresolved']=info['unresolved']
   t['argv']=t['argv'].copy();t['argv'][4]=cfg['source'];t['argv'][-1]=str(path)
  shots.append(t)
 shots+=[base['thread'],base['cup']]
 edit=[[t['id'],min(t['frames']),max(t['frames'])] for t in shots]
 assert sum(b-a+1 for _,a,b in edit)==480
 Path('cfg/edit.json').write_text(json.dumps(edit,indent=2))
 def layer(name,out,source,deps=[],verify=None):
  t={'id':name,'outputs':[out],'deps':deps,'inputs':['codezero_v6/media.py',*source],'identity':sys.version if name!='encode' else subprocess.check_output(['ffmpeg','-version']).decode().splitlines()[0],'argv':['python3','codezero_v6/media.py',name,'{out}']}
  if verify:t['verify']=verify
  return t
 ids=[t['id'] for t in shots]
 timing=['cfg/timing.json','source/E002_D01.wav','source/E002_D02.wav']
 shots.append(layer('mix','build/dialogue.wav',timing))
 shots.append(layer('captions','build/review.te.srt',timing+['cfg/telugu.json']))
 shots.append(layer('encode','build/review.mp4',['cfg/edit.json','cfg/fonts/NotoSansTelugu-Regular.ttf'],ids+['mix','captions'],['python3','codezero_v6/media.py','check','{out}']))
 spec=dict(shots=shots,renderer_identity='E002 Native • 24 fps • Blender 4.3.2')
 Path('shot_spec.json').write_text(json.dumps(spec,indent=2))
 print('jobs',[(t['id'],len(t.get('frames',[]))) for t in shots])
if __name__=='__main__':make()
