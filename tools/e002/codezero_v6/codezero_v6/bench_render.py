"""Original E002 renderer scoped to one measured camera cut. Never saves a .blend."""
import bpy,json,sys,hashlib,time
from pathlib import Path
cfg,destination,number=sys.argv[sys.argv.index('--')+1:]
cut=json.loads(Path(cfg).read_text())
rig=json.loads(Path('rig.json').read_text())
out=Path(destination);out.mkdir(exist_ok=True,parents=True)
frame=int(number)
s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=8
assert bpy.app.version_string=='4.3.2' and s.cycles.seed==0 and s.render.fps==24
s.cycles.device='CPU'
entry=Path('codezero_v6/render_native_opening_or_cup.py')
head,body=entry.read_text().split('for f in frames:',1)
env={'__file__':str(entry.resolve()),'d':out,'frames':[frame]}
exec(head.split('\nd=P')[0],env)
def changes():
 if cut['shift']:s.camera.data.shift_x+=cut['shift']
 if rig['scale']!=1:
  # Real pose-bone edit, transient in the private benchmark only.
  for ob,b in [('Lakshmi armature','head'),('Krishna actual source native rig','Head')]:
   bone=bpy.data.objects[ob].pose.bones[b];bone.scale*=rig['scale']
   bone.keyframe_insert(data_path='scale',frame=frame)
  s.frame_set(frame);bpy.context.view_layer.update()
  assert abs(bone.scale.x-rig['scale'])<1e-4
env['changes']=changes
# Identical render settings and original per-file guard on both sides.
exec('for f in frames:'+body.replace('p=d/', 'changes();p=d/'),env)
p=out/f'{frame:04d}.png'
if cut.get('receipt',False):p.with_suffix('.ok').write_text(json.dumps({'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}))
