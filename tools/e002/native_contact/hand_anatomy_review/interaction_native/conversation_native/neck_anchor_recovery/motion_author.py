"""Native limited dialogue motion repair. All original shape data, rig bind and source checkpoint retained. Only new facial/head pose actions; no replacement character or audio."""
import bpy,numpy as np,math,json,hashlib
from pathlib import Path
from mathutils import Quaternion,Vector
P=Path(__file__).resolve().parent
s=bpy.context.scene;er=bpy.data.objects['Lakshmi armature'];hr=bpy.data.objects['Krishna actual source native rig'];e=bpy.data.objects['Lakshmi unique elderly female body'];h=bpy.data.objects['E002 / 008 • animated geometry'];E=e.data.shape_keys.key_blocks;H=h.data.shape_keys.key_blocks
def sha(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def loc(a):return np.array([v.co[:]for v in a.data],dtype=np.float64)
B=loc(E['Basis']);J=loc(E['Measured jaw opening'])-B;elder_hash={k.name:sha(loc(k)) for k in E};hero_hash={k.name:sha(loc(k))for k in H}
def smooth(l,r,x):v=np.clip((x-l)/(r-l),0,1);return v*v*(3-2*v)
# Existing "jaw opening" displaced both upper and lower loops together; central lower lip
# at z=1.35917m shifted -7.77mm, upper lip at z=1.36455m shifted -6.42mm. This is only
# a ~1.35mm aperture change. Preserve original key and author differential lip/jaw correction.
x,y,z=B.T
# near front of mouth only, taper at corners and into cheeks/chin. No eyebrow/neck involvement.
front=smooth(-.102,-.115,y);width=np.exp(-((x/.024)**4));zmask=smooth(1.339,1.351,z)*smooth(1.378,1.371,z)
w=front*width*zmask
upper=smooth(1.3608,1.365,z)
# Desired opening delta: ~9mm lower lip motion, upper lip restrained, not simultaneous jaw translation.
lower_mag=.009*np.exp(-((z-1.3548)/.015)**2)
upper_mag=.0028*np.exp(-((z-1.3662)/.007)**2)
target=J.copy();target[:,2]=J[:,2]*(1-w)+w*((1-upper)*(-lower_mag)+upper*upper_mag)
target[:,1]=J[:,1]*(1-w)+w*((1-upper)*(-.001)+upper*(-.0003))
D=target-J
K=e.shape_key_add(name='D01 anchored differential mouth opening',from_mix=False);K.data.foreach_set('co',np.asarray(B+D,dtype=np.float32).ravel());K.slider_min=0.;K.slider_max=1.
assert elder_hash=={k:sha(loc(E[k]))for k in elder_hash};assert hero_hash=={k:sha(loc(H[k]))for k in hero_hash}
# Source action copy keeps previous native animation in original action data. Modify copies only.
def copy_action(o,suffix):
 if o.animation_data and o.animation_data.action:
  orig=o.animation_data.action;orig.use_fake_user=True;o.animation_data.action=orig.copy();o.animation_data.action.name=orig.name+suffix
for o in [er,hr,e.data.shape_keys,h.data.shape_keys,s.camera,s.camera.data]+[bpy.data.objects[n]for n in ('l pupil','r pupil','l warm iris','r warm iris')]:copy_action(o,' | NECK ANCHOR MOTION TEST')
s.frame_set(1);bpy.context.view_layer.update()
# Exact previously accepted baseline actor pose + tested static matched reciprocal gaze orientation.
e0=Quaternion((0.9935835599899292,0.11266150325536728,0.0084987198933959,-0.005193375516682863))
e1=Quaternion((0.9291642308235168,0.03642784059047699,-0.35151126980781555,0.10847453773021698))
h0=hr.pose.bones['Head'].rotation_quaternion.copy();h1=Quaternion((0.9377641081809998,-0.07355558127164841,0.3300427198410034,0.07911890745162964))
targets={'l pupil':(0.0284357667,-0.0787828043,0.0856765211),'l warm iris':(0.0284357369,-0.0787828341,0.0841765329),'r pupil':(-0.0321509838,-0.0788494200,0.0857139230),'r warm iris':(-0.0321510136,-0.0788494498,0.0842139423)}
eyes={n:bpy.data.objects[n].location.copy() for n in targets}
def interp(points,t):
 if t<=points[0][0]:return points[0][1]
 for (a,x),(b,y) in zip(points,points[1:]):
  if t<=b:
   u=(t-a)/(b-a);u=u*u*(3-2*u);return x*(1-u)+y*u
 return points[-1][1]
# Native every-frame keys. Reuse source actual Telugu vowel/consonant cues; differential closure.
src=json.loads((P.parent/'conversation_visemes.json').read_text());values={(x['actor'],x['frame']):x['values'] for x in src['frames_data']}
frames=list(range(1,217))
# Avoid repeatedly running expensive depsgraph; compute the original voice shape values directly.
for f in frames:
 t=(f-1)/24.
 a=interp([(0,.52),(.75,.82),(1.6,.96),(3.4,1.),(4.24,.90),(4.85,.92),(5.43,.96),(7.89,.92),(9,.84)],t)
 b=interp([(0,.27),(.7,.31),(1.8,.77),(3.5,.86),(4.4,.79),(5.43,.62),(6.7,.42),(7.91,.85),(9,.91)],t)
 ep=er.pose.bones['head'];ep.location=(0,0,0);ep.rotation_quaternion=e0.slerp(e1,a);ep.keyframe_insert('location',frame=f);ep.keyframe_insert('rotation_quaternion',frame=f)
 hp=hr.pose.bones['Head'];hp.rotation_quaternion=h0.slerp(h1,b);hp.keyframe_insert('rotation_quaternion',frame=f)
 # Eye motion leads the head subtly. Keep original eye geometry and skin.
 for n,goal in targets.items():
  o=bpy.data.objects[n];o.location=eyes[n].lerp(Vector(goal),min(1,a+.08));o.keyframe_insert('location',frame=f)
 ev=values.get(('elder',f),[0,0,0,0,0]);jaw,round_,wide,close,dental=map(float,ev)
 # Keep bilabials closed, use source phoneme shape values rather than amplitude.
 E['Measured jaw opening'].value=min(1,jaw*1.25*(1-close*.55));E['Measured jaw opening'].keyframe_insert('value',frame=f)
 K.value=E['Measured jaw opening'].value;K.keyframe_insert('value',frame=f)
 E['Rounded vowel mouth'].value=min(1,round_*1.12);E['Rounded vowel mouth'].keyframe_insert('value',frame=f)
 E['Wide vowel mouth'].value=min(1,wide*1.12);E['Wide vowel mouth'].keyframe_insert('value',frame=f)
 for k,v in [('Warm reassurance expression',interp([(0,.38),(.73,.58),(2.2,.72),(4.25,.48),(5.4,.50),(7.9,.69),(9,.64)],t)),('Worried quiet expression',interp([(0,.4),(2.2,.25),(4.3,.45),(6.3,.68),(8.6,.38),(9,.35)],t))]:
  E[k].value=v;E[k].keyframe_insert('value',frame=f)
 # Hero listener and speaker: actual existing face keys, widen visible speaking mouth moderately.
 hv=values.get(('hero',f),[0,0,0,0,0]);H['D01_D02 • jaw'].value=min(1,float(hv[0])*1.25*(1-float(hv[3])*.45));H['D01_D02 • jaw'].keyframe_insert('value',frame=f)
 H['D01_D02 • gaze_right'].value=.25+.55*b;H['D01_D02 • gaze_right'].keyframe_insert('value',frame=f);H['D01_D02 • gaze_up'].value=.15+.35*b;H['D01_D02 • gaze_up'].keyframe_insert('value',frame=f)
# Intent-preserving shot direction: wide two-shot lead-in, elder face for D01, hero face for D02.
cam=s.camera;cam.rotation_mode='QUATERNION'
for f,mode in [(1,'wide'),(20,'wide'),(21,'elder'),(128,'elder'),(129,'hero'),(191,'hero'),(192,'elder'),(216,'elder')]:
 if mode=='wide':target=Vector((-.088,-.295,1.06));dr=Vector((-.95,-1.92,.34));lens=36.
 elif mode=='elder':target=Vector((-.11,-.38,1.28));dr=Vector((-.83,-.68,.10));lens=48.
 else:target=Vector((-.31,-.177,1.25));dr=Vector((.63,-1.43,.06));lens=49.
 cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
# Remove stale camera keys that would override new shot choice. Existing camera action stores
# all source per-frame keys, so replace values for every frame explicitly from shot constants.
for f in frames:
 mode='wide' if f<=20 else 'elder' if f<=128 or f>=192 else 'hero'
 if mode=='wide':target=Vector((-.088,-.295,1.06));dr=Vector((-.95,-1.92,.34));lens=36.
 elif mode=='elder':target=Vector((-.11,-.38,1.28));dr=Vector((-.83,-.68,.10));lens=48.
 else:target=Vector((-.31,-.177,1.25));dr=Vector((.63,-1.43,.06));lens=49.
 cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
s.frame_set(50);bpy.context.view_layer.update();s.render.use_sequencer=False;s.render.resolution_x=240;s.render.resolution_y=426;s.cycles.samples=6;s.cycles.use_denoising=False;s.render.use_persistent_data=True
# Preserve source unchanged, produce actual native editable motion candidate. No delivery approval.
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Anchored_Neck_Dialogue_Motion_Candidate.blend'))
print('SAVED anchored motion candidate; mouth correction lower/upper central delta',target[0] if False else D[513,2],D[468,2],'head gap mm',(er.pose.bones['head'].head-er.pose.bones['neck'].tail).length*1000,flush=True)
