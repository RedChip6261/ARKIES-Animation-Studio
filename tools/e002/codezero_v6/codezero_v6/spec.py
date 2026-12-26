from scan import scan,mapping,h
from pathlib import Path
import json,subprocess
def render_node(k,frames=None):
 cfg,info=scan(k);name,a,b=mapping[k]
 config='cfg/'+k+'.json';inputs=[config,cfg['source'],cfg['entry'],'codezero_v6/native.py','cfg/'+k+'_assets.json']+info['files']
 if k=='opening':inputs+=[cfg['timing'],*cfg['authored_pcm']]
 return dict(id=k,inputs=inputs,identity='Cycles CPU '+info['blender'],env_keys=['OCIO','BLENDER_SYSTEM_DATAFILES'],frames=frames or list(range(a,b+1)),size=cfg['size'],quality=[cfg['size'],cfg['samples'],cfg['seed']],threads=cfg['threads'],unresolved=info['unresolved'],argv=['blender','-b','--factory-startup','--disable-autoexec',cfg['source'],'-t',str(cfg['threads']),'--python-exit-code','1','-P','codezero_v6/native.py','--',config],outputs=['frames/'+k],timeout=7200)
if __name__=='__main__':
 import sys
 if '--probe' in sys.argv:
  t=render_node('thread',[82]);t['id']='probe';t['outputs']=['frames/probe']
  Path('probe.json').write_text(json.dumps(dict(shots=[t],renderer_identity='Blender 4.3.2')))
 else:
  r=[render_node(k) for k in mapping]
  Path('shot_spec.json').write_text(json.dumps(dict(shots=r,renderer_identity='Blender 4.3.2'),indent=2))
