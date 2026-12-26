"""Run the original ARKIES Cycles entry point with an explicit list of missing frames."""
import bpy,sys,json,hashlib,time,os
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
cfg=json.loads(Path(args[0]).read_text())
out=Path(args[1]); out.mkdir(parents=True,exist_ok=True)
frames=[int(f) for f in args[2].split(',')]
s=bpy.context.scene
s.cycles.device='CPU';s.cycles.seed=cfg['seed']
s.render.threads_mode='FIXED';s.render.threads=cfg['threads']
if cfg.get('camera_delta'):s.camera.data.shift_x+=cfg['camera_delta']
if cfg.get('rig'):
 rig=json.loads(Path(cfg['rig']).read_text())
 ob=bpy.data.objects[rig['object']]
 ob.pose.bones[rig['bone']].scale[1]*=rig['scale']
if cfg.get('timing'):
 c=json.loads(Path(cfg['timing']).read_text())
 if c['onsets']!=cfg['authored_onsets'] or any(hashlib.sha256(Path(k).read_bytes()).hexdigest()!=v for k,v in cfg['authored_pcm'].items()):raise ValueError('Rebake face curves to revised PCM / cue times first')
for snd in bpy.data.sounds:
 if Path(snd.filepath).name=='Conversation_D01_D02_Original_PCM.wav':snd.filepath=str(Path('source',Path(snd.filepath).name).resolve())
entry=Path(cfg['entry']);code=entry.read_text()
if cfg['id']=='cup':sys.argv.append('--cup')
head,body=code.split('for f in frames:',1)
head=head.split('\nd=P')[0]
assert 'bpy.ops.render.render' in body and 's.cycles.samples=4' in head
scope={'__file__':str(entry.resolve()),'d':out,'frames':frames}
exec(compile(head,str(entry),'exec'),scope)
s.render.resolution_x,s.render.resolution_y=cfg['size'];s.cycles.samples=cfg['samples']
assert s.render.engine=='CYCLES' and s.render.fps==24 and not s.render.use_sequencer
assert bpy.app.version_string==cfg['blender'] and s.cycles.seed==cfg['seed']
body=compile('for f in frames:'+body,str(entry),'exec')
for f in frames:
 t=time.monotonic()
 scope['frames']=[f]
 exec(body,scope)
 p=out/f'{f:04d}.png'
 record={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'seconds':time.monotonic()-t,'frame':f}
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(record));os.replace(tmp,p.with_suffix('.ok'))
 print('V6-FRAME',f,round(record['seconds'],3),flush=True)
