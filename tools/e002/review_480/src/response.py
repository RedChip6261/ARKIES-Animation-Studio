"""Extend the preserved seated action for the unanswered question and the warning."""
from pathlib import Path
import json,sys,os,bpy,math,numpy as np
from mathutils import Quaternion
s=bpy.context.scene
K='E002 / 008 • animated geometry';L='Lakshmi unique elderly female body'
rms=np.load('assets/voice.npy')
def bump(f,c,w):return math.exp(-.5*((f-c)/w)**2)
def ramp(f,a,b):
 x=max(0.,min(1.,(f-a)/(b-a)));return x*x*(3-2*x)
def env(f,which):
 return .64*rms[f-1,which]+.21*rms[f,which]+.15*rms[f-2,which]
def put(fc,pairs):
 fc.keyframe_points.clear();fc.keyframe_points.add(len(pairs));fc.keyframe_points.foreach_set('co',[x for pair in pairs for x in pair])
 for p in fc.keyframe_points:p.interpolation='LINEAR'
 fc.update()
frames=range(565,1201)
for i,name in enumerate([K,L]):
 o=bpy.data.objects[name];a=o.data.shape_keys.animation_data.action
 for c in a.fcurves:
  key=c.data_path.split('"')[1].split(' • ')[-1].lower()
  def val(f):
   v=env(f,i)
   if key in ('jaw','measured jaw opening'):return v*(.835 if i else .93)
   if 'round' in key:return v*(.345+.3*math.sin(f*.62+.35))
   if 'wide' in key:return v*(.37+.26*math.cos(f*.54))
   if key in ('close','bilabial lip closure'):return max(0,(.21-v)*3.3) if rms[max(0,f-5):f+3,i].max()>.15 else 0
   if 'dental' in key:return v*(.25+.2*math.cos(f*.95))
   if 'differential mouth' in key:return v*.50
   if 'blink' in key:return max(bump(f,t,1.48) for t in ([591,755,836,989,1105,1172] if i else [580,657,780,850,960,1008,1074,1155]))
   if 'gaze_right'in key:return .64
   if 'gaze_left'in key:return .02
   if 'gaze_down'in key:return .61*(1-ramp(f,760,805))+.3*bump(f,945,16)+.49*ramp(f,1110,1190)
   if 'gaze_up'in key:return .55*ramp(f,810,850)*(1-ramp(f,1090,1160))
   if 'sad'in key:return .71+.18*bump(f,1040,18)
   if 'worried'in key:return .49+.42*bump(f,960,37)+.33*bump(f,1105,40)
   if 'protective'in key:return .52*bump(f,953,21)
   if 'warm'in key:return .43*bump(f,897,25)+.21*bump(f,1050,67)
   return c.evaluate(215)
  put(c,[(f,max(0,min(1,val(f))))for f in frames])
for i,name in enumerate(['Krishna actual source native rig','Lakshmi armature']):
 o=bpy.data.objects[name];a=o.animation_data.action
 for bn,share in ([('Neck',.42),('Head',.58)] if not i else [('neck',.38),('head',.62)]):
  b=o.pose.bones[bn]
  ch=[a.fcurves.find(b.path_from_id('rotation_quaternion'),index=j)for j in range(4)]
  if not all(ch):continue
  q0=Quaternion([c.evaluate(215) for c in ch]).normalized()
  q1=Quaternion([c.evaluate(146 if not i else 62) for c in ch]).normalized()
  qs=[]
  for f in frames:
   if i:
    nod=3.4*bump(f,684,45)-1.6*bump(f,825,40)+2.6*bump(f,888,7)+2.5*bump(f,948,11)+1.8*bump(f,1095,24)
    turn=-2.6*bump(f,718,40)+2.9*bump(f,1008,41)+3.8*ramp(f,1098,1189)
    lean=-3.4*bump(f,888,54)+2.8*bump(f,1044,53)
   else:
    nod=5.3*bump(f,701,72)-2.4*bump(f,855,32)+3.8*bump(f,952,24)-3.3*bump(f,1044,42)+4.6*ramp(f,1090,1160)
    turn=-3.3*bump(f,641,34)+4.1*bump(f,1038,47)-6*ramp(f,1090,1177)
    lean=2.4*bump(f,736,36)-3.4*bump(f,1040,47)
   nod+=.42*math.sin(f*.073)+.9*env(f,i)
   q=q0.slerp(q1,.70*bump(f,762,68)+.39*bump(f,1039,40))
   for axis,t in [((1,0,0),nod),((0,1,0),turn),((0,0,1),lean)]:q=q@Quaternion(axis,math.radians(share*t))
   qs.append(q.normalized())
  for j,c in enumerate(ch):put(c,[(f,q[j]) for f,q in zip(frames,qs)])
s.frame_start=565;s.frame_end=1200;s.frame_set(816);s.render.use_sequencer=False;s['v6_review_scope']='D04-D06 seated reaction layer, source time 565-1200'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('assets/response.blend').resolve()),compress=True,relative_remap=False)
# The new layer uses cache_native's unchanged evaluation code.
main=Path('src/cache_native.py').read_text().split('for k in sys.argv[sys.argv.index')[0]
exec(compile(main,'src/cache_native.py','exec'))
sources['response']='assets/response.blend'
keyframes=lambda name:sorted(set(range(565,1201,3))|{1200,780,836,850,960,1008,1105})
cache('response')
