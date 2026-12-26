"""Native Blender facial performance diagnostic from exact approved thread scene.
Only add local hero portrait keys and new dialogue actions; original source untouched.
Original arm/hand/rest geometry, sari and skin neutral preserved. Facial style remains
the established cel-style source, not a replacement head or external image."""
import bpy,sys,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from native_krishna import get_components
s=bpy.context.scene;s.frame_set(25)
hero=bpy.data.objects['E002 / 008 • animated geometry']
elder=bpy.data.objects['Lakshmi unique elderly female body']
hr=bpy.data.objects['Krishna actual source native rig']
er=bpy.data.objects['Lakshmi armature']
data=json.loads((P/'conversation_visemes.json').read_text())
N=data['frames'];FS=data['fps']
table={(x['actor'],x['frame']):np.array(x['values'])for x in data['frames_data']}
src_actions=set(a.name for a in bpy.data.actions)
# snapshot the exact accepted standing/step pose, excluding the thread interaction itself.
base={r.name:{b.name:b.matrix_basis.copy()for b in r.pose.bones}for r in (hr,er)}
def preserve_animation(dat):
 ad=dat.animation_data
 if ad and ad.action: ad.action.use_fake_user=True
 if ad:dat.animation_data_clear()
def xyz(verts):return np.array([v.co[:] for v in verts],dtype=np.float64)
def sha(arr):return hashlib.sha256(np.asarray(arr,dtype='<f4').tobytes()).hexdigest()
basis=xyz(hero.data.shape_keys.key_blocks['Basis'].data)
old_keys={k.name:sha(xyz(k.data)) for k in hero.data.shape_keys.key_blocks}
old_elder={k.name:sha(xyz(k.data)) for k in elder.data.shape_keys.key_blocks}
rest={r.name:{b.name:sha(np.array(b.matrix_local))for b in r.data.bones}for r in (hr,er)}
p=get_components(hero,'01 krishna / portrait');e=get_components(hero,'01 krishna / expression')
right=basis[e[0]].mean(0)-basis[e[6]].mean(0);right[2]=0;right/=np.linalg.norm(right)
forward=np.cross(right,[0,0,1]);up=np.array([0.,0.,1.]); mouth=basis[e[12]].mean(0)
# Local face-space masks: limit delta to the actual original face, not face-bound hair/ears/neck.
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def shoulder_mask(x,z,de):
 return np.exp(-((x/.041)**2+(z/.034)**2))*sm(-.028,-.003,de)
headidx=p[0];D=basis[headidx]-mouth;xx=D@right;zz=D[:,2];dd=D@forward
W=shoulder_mask(xx,zz,dd)
def newkey(name,delta):
 k=hero.shape_key_add(name=name,from_mix=False);k.slider_min=0;k.slider_max=1
 k.data.foreach_set('co',np.asarray(basis+delta,dtype=np.float32).ravel());return k
def facial_delta(kind):
 a=np.zeros_like(basis)
 # Smooth actual lower-face skin support and restrained open/round interior deformation.
 if kind=='jaw':
  a[headidx]+=up[None,:]*(W*np.where(zz<0,-.0085,.0018)*np.exp(-(xx/.045)**2))[:,None]
  for comp in [12,13]:
   i=e[comp];q=basis[i]-mouth;u=q@right;v=q[:,2];edge=np.clip(1-(u/.024)**2,0,1)
   if comp==12:
    # Mouth surface is original dark lip patch, not an invented new painted mouth. Open up to 9mm.
    a[i]+=up*((v)*3.8*edge-.0029*edge)[:,None]+forward*(edge*.0020)[:,None]
   else:a[i]+=up*(-.0071*edge)[:,None]+forward*(.0014*edge)[:,None]
 if kind=='round':
  a[headidx]+=(-right[None,:]*(xx*W*.13)[:,None]+forward*(W*.0014)[:,None])
  for comp in [12,13]:
   i=e[comp];q=basis[i]-mouth;u=q@right;a[i]+=-right*(u*.30)[:,None]+forward*.0011
 if kind=='wide':
  a[headidx]+=right[None,:]*(xx*W*.14)[:,None]
  for comp in [12,13]:
   i=e[comp];u=(basis[i]-mouth)@right;a[i]+=right*(u*.18)[:,None]
 if kind=='close':
  for comp in [12,13]:
   i=e[comp];q=basis[i]-mouth
   if comp==12:a[i]+=-up*(q[:,2]*.63)[:,None]+forward*.0007
   else:a[i]+=up*.0007
 if kind=='dental':
  # Narrow, gently widened speech mouth for dental/retroflex consonants.
  i=e[12];q=basis[i]-mouth;a[i]+=up*(q[:,2]*.8-.0004)[:,None]+right*((q@right)*.06)[:,None]
 if kind=='sad':
  for comp in [4,10]:
   i=e[comp];q=basis[i]-basis[i].mean(0);u=q@right
   # Brow inner corners raised, outer corners slightly lower; unequal eyes retain character.
   toward_center=-1 if comp==4 else 1
   a[i]+=up*(.0016+toward_center*.0024*u/max(.001,np.max(np.abs(u))))[:,None]
  for comp in [12,13]:
   i=e[comp];u=(basis[i]-mouth)@right;a[i]+=-up*(.0012*np.clip((u/.022)**2,0,1))[:,None]
 if kind=='blink':
  # Existing eye patches are true 3D curved surfaces. Compress visible white and contours
  # toward a subtly lowered natural lid line. Leave brow/eyebrow unaffected.
  for eyeoff in [0,6]:
   center=basis[e[eyeoff]].mean(0);z=center[2]-.001
   for comp in [eyeoff,eyeoff+1,eyeoff+2,eyeoff+3]:
    i=e[comp];a[i]+=up*((z-basis[i,2])*.91)[:,None]
 if kind in ['gaze_right','gaze_left','gaze_up','gaze_down']:
  # Eye color (iris/pupil) resides on an existing 41x15 eye surface. A boundary-fixed
  # continuous warp shifts the central iris-bearing area, without moving the eye rims.
  unit=right if 'right' in kind or 'left' in kind else up
  scale=.0026 if 'right'in kind else -.0026 if 'left'in kind else .0015 if 'up'in kind else -.0015
  for eyeoff in [0,6]:
   i=e[eyeoff];q=basis[i]-basis[i].mean(0);u=q@right;z=q[:,2];shape=sm(1.,.08,np.abs(u)/max(.001,np.max(np.abs(u))))*sm(1.,.17,np.abs(z)/max(.001,np.max(np.abs(z))))
   a[i]+=unit*(shape*scale)[:,None]
 return a
keys={}
for kind in ['jaw','round','wide','close','dental','sad','blink','gaze_right','gaze_left','gaze_up','gaze_down']:
 keys[kind]=newkey('D01_D02 • '+kind,facial_delta(kind))
assert old_keys=={k:sha(xyz(hero.data.shape_keys.key_blocks[k].data))for k in old_keys}
assert old_elder=={k:sha(xyz(elder.data.shape_keys.key_blocks[k].data))for k in old_elder}
# Exact original body source snapshot for all pose bones. New facial-only action.
for r in (hr,er):
 preserve_animation(r)
 for b in r.pose.bones:
  b.matrix_basis=base[r.name][b.name]
  b.rotation_mode='QUATERNION'
  b.keyframe_insert('location',frame=1);b.keyframe_insert('rotation_quaternion',frame=1);b.keyframe_insert('scale',frame=1)
 if r.animation_data and r.animation_data.action:r.animation_data.action.name='D01_D02 conversation — '+r.name
bpy.context.view_layer.update(); s.frame_set(1)
# Freeze non-face actions in the new candidate only (old action retained fake user).
# Cup/pitcher stay at original courtyard props' resting placement; no sip or knot action.
for obj in [bpy.data.objects.get(n)for n in ('Buttermilk cup','Pouring pitcher','Pitcher lip','Pitcher handle','Churn grip crossbar','Churn wooden spindle')]:
 if obj:
  mw=obj.matrix_world.copy();preserve_animation(obj);obj.matrix_world=mw
# Face geometry uses current shape key data. Explicit inactive speech states every frame.
preserve_animation(hero.data.shape_keys);preserve_animation(elder.data.shape_keys)
for k in hero.data.shape_keys.key_blocks:
 if k.name!='Basis':k.value=0
for k in elder.data.shape_keys.key_blocks:
 if k.name!='Basis':k.value=0
# Hold baseline at first frame while computing true actor eye points and principal orientation.
def mesh_center(obj):
 return sum((obj.matrix_world@v.co for v in obj.data.vertices),Vector((0,0,0)))/len(obj.data.vertices)
def rig_transform(r,bname):
 b=r.pose.bones[bname];return r.matrix_world@b.matrix@r.data.bones[bname].matrix_local.inverted()
Ht=rig_transform(hr,'Head')
heroeyes=[Ht@Vector(basis[e[j]].mean(0))for j in (0,6)]
eldereyes=[mesh_center(bpy.data.objects[x+' original eyeball'])for x in ('l','r')]
eyepoints={'hero':(heroeyes[0]+heroeyes[1])*.5,'elder':(eldereyes[0]+eldereyes[1])*.5}
hforward=(Ht.to_3x3()@Vector(forward)).normalized()
epup=(mesh_center(bpy.data.objects['l pupil'])+mesh_center(bpy.data.objects['r pupil']))*.5
eforward=(epup-eyepoints['elder']).normalized()
# Use actual eyes as gaze targets. Do not snap whole head by 90 degrees.
def yaw_delta(cur,targ):
 a=Vector((cur.x,cur.y,0)).normalized();b=Vector((targ.x,targ.y,0)).normalized()
 return math.atan2(a.cross(b).z,a.dot(b))
def pitch_delta(cur,targ):
 return math.asin(max(-1.,min(1.,targ.z)))-math.asin(max(-1.,min(1.,cur.z)))
hdir=(eyepoints['elder']-eyepoints['hero']).normalized();edir=-hdir
HY=math.degrees(yaw_delta(hforward,hdir));HP=math.degrees(pitch_delta(hforward,hdir))
EY=math.degrees(yaw_delta(eforward,edir));EP=math.degrees(pitch_delta(eforward,edir))
print('Measured initial head/gaze differences',HY,HP,EY,EP, 'eyes',eyepoints)
# Head and neck quaternion changes along actual measured axes. No scale/translation altered.
bones={}
for r,bn in [(hr,'Head'),(er,'head')]:
 pb=r.pose.bones[bn];bones[r.name]=(pb.rotation_quaternion.copy(),(r.matrix_world@pb.matrix).to_quaternion())
def interp(points,t):
 if t<points[0][0]:return points[0][1]
 for (a,x),(b,y) in zip(points,points[1:]):
  if t<=b:
   u=(t-a)/(b-a);u=u*u*(3-2*u);return x*(1-u)+y*u
 return points[-1][1]
def pulse(t,center,width=.115):
 v=abs(t-center)/width
 return (1-v*v)**2 if v<1 else 0.
def blink(t,centers):return min(1,sum(pulse(t,c,.125) for c in centers))
def head(r,bn,yaw,pitch,side):
 pb=r.pose.bones[bn];bq,worldq=bones[r.name]
 q1=Quaternion((0,0,1),math.radians(yaw));q2=Quaternion(side,math.radians(pitch))
 local=worldq.inverted()@q1@q2@worldq
 pb.rotation_quaternion=(bq@local).normalized()
 pb.keyframe_insert('rotation_quaternion',frame=f)
# Native iris objects have source actions; detach and retain, then new tiny orbit movement.
iris={}
for side in ('l','r'):
 for kind in ('pupil','warm iris'):
  o=bpy.data.objects[f'{side} {kind}'];iris[o.name]=(o.location.copy(),o.rotation_quaternion.copy() if o.rotation_mode=='QUATERNION' else o.rotation_euler.copy())
  preserve_animation(o)
# Keep lid curve source actions untouched: old hide_render keys only, no position adapt.
elder_right=(eldereyes[0]-eldereyes[1]).normalized()
hero_right=(heroeyes[0]-heroeyes[1]).normalized()
# Calibrate local pupil tangent once on frozen pose; avoids expensive full-world reevaluation per frame.
pupil_local_shift={}
bpy.context.view_layer.update()
for side in ('l','r'):
 center=mesh_center(bpy.data.objects[f'{side} original eyeball']);cur=mesh_center(bpy.data.objects[f'{side} pupil']);direction=(cur-center).normalized()
 target=(eyepoints['hero']-center).normalized();tangent=target-direction*target.dot(direction);delta=tangent*.0022
 if delta.length>.0012:delta=delta.normalized()*.0012
 for kind in ('pupil','warm iris'):
  o=bpy.data.objects[f'{side} {kind}'];parentRot=(o.matrix_world@o.matrix_basis.inverted()).to_3x3();pupil_local_shift[o.name]=parentRot.inverted()@delta
emotion=[]
for f in range(1,N+1):
 t=(f-1)/FS
 # A shared emotional beat: elder notices his downcast look, gentle concern; Krishna
 # lifts gaze during her sentence, looks away while confessing and glances back near response.
 hlook=interp([(0,.16),(.5,.20),(1.65,.60),(2.9,.70),(4.45,.48),(5.15,.43),(6.3,.30),(7.45,.41),(8.55,.66),(9,.55)],t)
 elook=interp([(0,.55),(.60,.81),(4.2,.85),(5.45,.90),(7.85,.92),(9,.82)],t)
 hy=np.clip(HY*hlook,-38.,38.);hp=np.clip(HP*hlook,-10.,13.)+interp([(0,-4),(1.5,-2),(3,0),(5.5,-3),(6.5,-5),(8.4,0),(9,-1)],t)
 ey=np.clip(EY*elook,-31.,31.);ep=np.clip(EP*elook,-8.,8.)+interp([(0,1),(1.3,-1.5),(3.9,0),(5.8,-1),(7.8,-2),(9,0)],t)
 # Motion is small and eased with no artificial rhythmic head-bob.
 head(hr,'Head',hy,hp,hero_right)
 head(er,'head',ey,ep,elder_right)
 hv=table.get(('hero',f),np.zeros(5));ev=table.get(('elder',f),np.zeros(5))
 for k,w in zip(['jaw','round','wide','close','dental'],hv):
  keys[k].value=float(w);keys[k].keyframe_insert('value',frame=f)
 hx=interp([(0,.10),(.5,.20),(1.6,.67),(3.5,.78),(4.55,.33),(5.4,.20),(7.2,.12),(8.7,.74),(9,.60)],t)
 hgv=interp([(0,-.75),(.8,-.6),(1.6,.40),(3,.45),(4.5,-.35),(5.6,-.75),(7.4,-.25),(8.7,.35),(9,.15)],t)
 hblink=blink(t,[.35,2.31,4.79,6.33,8.43])
 hvals={'sad':interp([(0,.65),(1.2,.48),(3.9,.55),(5.3,.82),(7.8,.91),(9,.63)],t),
        'blink':hblink,'gaze_right':hx*(1-hblink),'gaze_left':0.,'gaze_up':max(0,hgv)*(1-hblink),'gaze_down':max(0,-hgv)*(1-hblink)}
 for k,w in hvals.items():keys[k].value=float(w);keys[k].keyframe_insert('value',frame=f)
 E=elder.data.shape_keys.key_blocks
 for k,w in zip(['Measured jaw opening','Rounded vowel mouth','Wide vowel mouth','Bilabial lip closure','Tongue/dental mouth'],ev):
  E[k].value=float(w);E[k].keyframe_insert('value',frame=f)
 eb=blink(t,[.84,3.12,5.0,7.55,8.82])
 ex={'Natural eyelid blink':eb,
     'Worried quiet expression':interp([(0,.25),(.7,.58),(2.6,.67),(4.1,.48),(6.35,.62),(8.4,.49),(9,.37)],t),
     'Warm reassurance expression':interp([(0,.12),(1,.35),(3.4,.52),(4.5,.29),(6.2,.25),(8.5,.57),(9,.38)],t),
     'Protective warning expression':0.}
 for k,w in ex.items():E[k].value=float(w);E[k].keyframe_insert('value',frame=f)
 # Shift iris and pupils using calibrated rest tangent; head+eye bone carries them naturally.
 for name,shift in pupil_local_shift.items():
  o=bpy.data.objects[name];o.location=iris[name][0]+shift*elook*(1-eb);o.keyframe_insert('location',frame=f)
 if f%24==0:print('Authored frame',f,flush=True)
 emotion.append(dict(frame=f,time=round(t,5),hero_yaw=round(float(hy),4),hero_pitch=round(float(hp),4),elder_yaw=round(float(ey),4),elder_pitch=round(float(ep),4),hero_speech=hv.round(5).tolist(),elder_speech=ev.round(5).tolist(),hero_blink=round(hblink,5),elder_blink=round(eb,5)))
# Rename new actions, native curves remain editable. Original data preserved fake-user.
for ob in (hero,elder):
 if ob.data.shape_keys.animation_data and ob.data.shape_keys.animation_data.action:ob.data.shape_keys.animation_data.action.name='D01_D02 phoneme performance — '+('Krishna' if ob==hero else 'Ammamma')
for name in iris:
 o=bpy.data.objects[name]
 if o.animation_data and o.animation_data.action:o.animation_data.action.name='D01_D02 gaze — '+name
# Preserve original scene camera as datablock. New native camera action, alternating speaker coverage.
cam=s.camera;preserve_animation(cam);preserve_animation(cam.data)
cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
def camera_view(t):
 if t<.60 or 4.48<=t<5.26 or t>=8.17:
  target=Vector((-.088,-.295,1.05));dr=Vector((-.72,-2.04,.34));lens=36
 elif t<4.48:
  target=Vector((-.035,-.36,1.24));dr=Vector((-.62,-1.02,.13));lens=56
 else:
  target=Vector((-.31,-.177,1.17));dr=Vector((.40,-1.17,.15));lens=55
 return target,dr,lens
def cam_set(f):
 target,dr,lens=camera_view((f-1)/FS);cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens
for f in [1,16,109,128,198,N]:
 cam_set(f);cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
for ad in [cam.animation_data,cam.data.animation_data]:
 for fc in ad.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
s.render.fps=FS;s.render.fps_base=1;s.frame_start=1;s.frame_end=N
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.use_persistent_data=True;s.cycles.samples=5;s.cycles.use_denoising=False
# No copyrighted/added music. Keep dialogue-only source packed into a native sound strip.
# Clear only any inherited sequence strip in this independent copy.
seq=s.sequence_editor_create()
for strip in list(seq.sequences):seq.sequences.remove(strip)
snd=seq.sequences.new_sound('Original canonical D01 D02 dialogue only',str(P/'Conversation_D01_D02_Original_PCM.wav'),1,1)
# Use render compositor as original scene, VSE disabled for frame preview.
s.render.use_sequencer=False
# Keep a restrained neutral-warm fill so the real facial expressions are visible.
light=bpy.data.lights.new('Conversation face bounce','AREA');light.energy=28;light.shape='DISK';light.size=1.4;light.color=(1.,.91,.80);lo=bpy.data.objects.new('Conversation face bounce',light);s.collection.objects.link(lo);lo.location=(-.30,-1.45,1.78);lo.rotation_euler=(Vector((-.13,-.26,1.23))-lo.location).to_track_quat('-Z','Y').to_euler()
# Mark all speaker timing source and intent.
s['D01_D02_review_only']='9.0s excerpt of canonical 01.500–10.500. Exact dialogue PCM, no music. Manual Telugu phoneme/viseme annotation, no forced alignment claim.'
s['approved_source_sha256']='929729149fe81c7d8bda874af519f98f57d6e5502cc417fbb4657ab5b322be95'
assert old_keys=={k:sha(xyz(hero.data.shape_keys.key_blocks[k].data))for k in old_keys}
assert old_elder=={k:sha(xyz(elder.data.shape_keys.key_blocks[k].data))for k in old_elder}
assert rest=={r.name:{b.name:sha(np.array(b.matrix_local))for b in r.data.bones}for r in (hr,er)}
assert src_actions.issubset(set(a.name for a in bpy.data.actions))
newstats={k:{'changed_vertices':int(np.sum(np.linalg.norm(xyz(v.data)-basis,axis=1)>1e-6)),'max_delta_mm':round(float(np.linalg.norm(xyz(v.data)-basis,axis=1).max()*1000),3)}for k,v in keys.items()}
audit=dict(hero_basis_sha=sha(basis),old_hero_keys=old_keys,old_elder_keys=old_elder,rest_rig_hashes=rest,old_actions_retained=len(src_actions),new_hero_local_keys=newstats,initial_gaze_deg={'hero_yaw':HY,'hero_pitch':HP,'elder_yaw':EY,'elder_pitch':EP},frames=emotion,limits='No forced alignment; physically native shape keys. Hero original mouth is shallow stylized surface, not fully rigged oral cavity. Review only.')
(P/'conversation_native_authoring.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False))
s.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_D01_D02_Native_Conversation_Review.blend'))
print('DONE',newstats,'frames',N)
