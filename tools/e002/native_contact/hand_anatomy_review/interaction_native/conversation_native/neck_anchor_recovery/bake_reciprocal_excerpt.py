"""Critical stills only. Native actor eyes target actual partner. Head/neck connected, approved limb poses preserved."""
import bpy,numpy as np,math,json,sys
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent.parent))
from native_krishna import get_components
s=bpy.context.scene;er=bpy.data.objects['Lakshmi armature'];hr=bpy.data.objects['Krishna actual source native rig'];e=bpy.data.objects['Lakshmi unique elderly female body'];h=bpy.data.objects['E002 / 008 • animated geometry'];E=e.data.shape_keys.key_blocks;H=h.data.shape_keys.key_blocks
B=np.array([v.co[:]for v in H['Basis'].data]);idx=get_components(h,'01 krishna / expression');right=B[idx[0]].mean(0)-B[idx[6]].mean(0);right[2]=0;right/=np.linalg.norm(right);HF=np.cross(right,[0,0,1]);UP=Vector((0,0,1))
def center(o):return sum((o.matrix_world@v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
def hero_eyes():
 T=hr.matrix_world@hr.pose.bones['Head'].matrix@hr.data.bones['Head'].matrix_local.inverted();return [T@Vector(B[idx[k]].mean(0)) for k in (0,6)]
def elder_eyes():return [center(bpy.data.objects[f'{side} original eyeball'])for side in ('l','r')]
def Eforward():return ((center(bpy.data.objects['l pupil'])+center(bpy.data.objects['r pupil']))*.5-sum(elder_eyes(),Vector())*.5).normalized()
def Hforward():
 T=hr.matrix_world@hr.pose.bones['Head'].matrix@hr.data.bones['Head'].matrix_local.inverted();return (T.to_3x3()@Vector(HF)).normalized()
def rotate_around_bone(r,name,q):
 pb=r.pose.bones[name];m=r.matrix_world@pb.matrix;new=q.to_matrix().to_4x4()@m;new.translation=m.translation;pb.matrix=r.matrix_world.inverted()@new;bpy.context.view_layer.update()
def limit_q(a,b,maxdeg):
 q=a.normalized().rotation_difference(b.normalized());return Quaternion().slerp(q,min(1.,math.radians(maxdeg)/max(1e-8,q.angle)))
def angle(a,b):return math.degrees(a.normalized().angle(b.normalized()))
def aim_eye(side,target,maxdeg):
 eyeball=bpy.data.objects[f'{side} original eyeball'];cen=center(eyeball);p=center(bpy.data.objects[f'{side} pupil']);a=(p-cen).normalized();b=(target-cen).normalized();q=limit_q(a,b,maxdeg)
 for typ in ('pupil','warm iris'):
  o=bpy.data.objects[f'{side} {typ}'];m=o.matrix_world.copy();m2=q.to_matrix().to_4x4()@m;m2.translation=cen+q@(m.translation-cen);o.matrix_world=m2
 bpy.context.view_layer.update();c=(center(bpy.data.objects[f'{side} pupil'])-cen).normalized();return [angle(a,b),angle(c,b),math.degrees(q.angle)]
def set_camera(mode):
 em=sum(elder_eyes(),Vector())*.5;hm=sum(hero_eyes(),Vector())*.5
 if mode=='wide':
  target=(em+hm)*.5-Vector((0,0,.29));dr=Vector((-.58,-1.45,.30));lens=33.
 elif mode=='elder':
  target=em-Vector((0,0,.075));dr=Vector((-.91,-.58,.10));lens=47.
 elif mode=='hero':
  target=hm-Vector((0,0,.075));dr=Vector((.62,-1.27,.12));lens=51.
 elif mode=='reaction':
  target=em-Vector((0,0,.070));dr=Vector((-.91,-.58,.10));lens=47.
 else:raise ValueError(mode)
 cam=s.camera;cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens;bpy.context.view_layer.update()
 return {'target':list(target),'camera':list(cam.location),'lens':lens}
# Camera/speech at four actual native source poses. Do not change original actions; detach only in trial.
animated=[er,hr,e.data.shape_keys,h.data.shape_keys,s.camera,s.camera.data]+[bpy.data.objects[f'{side} {typ}']for side in ('l','r')for typ in ('pupil','warm iris')]
acts=[o.animation_data.action if o.animation_data else None for o in animated]
s.render.use_sequencer=False;s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100;s.cycles.samples=12;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],b.inputs['Determinator']);L.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(b.outputs['Image'],o.inputs['Image'])
# Facial bounce lower contrast and higher diagnostic sampling, no effects hiding any defects.
li=bpy.data.lights.new('Reciprocal acting soft fill','AREA');li.energy=8;li.shape='DISK';li.size=.85;li.color=(1,.93,.85);lo=bpy.data.objects.new('Reciprocal acting soft fill',li);s.collection.objects.link(lo);lo.location=(-.7,-.12,1.63);lo.rotation_euler=(Vector((-.065,-.29,1.30))-lo.location).to_track_quat('-Z','Y').to_euler()
out=P/'reciprocal_acting_v2_stills';rows=[];anchors={}
for f,mode in [(1,'wide'),(15,'wide'),(50,'elder'),(88,'elder'),(100,'elder'),(114,'elder'),(128,'elder'),(146,'hero'),(167,'hero'),(178,'hero'),(191,'hero'),(198,'reaction'),(210,'reaction'),(216,'reaction')]:
 for o,act in zip(animated,acts):
  if act:o.animation_data_create();o.animation_data.action=act
 s.frame_set(f);bpy.context.view_layer.update()
 bp={r.name:{b.name:b.matrix_basis.copy()for b in r.pose.bones}for r in (er,hr)};kv={d.name:[(k.name,k.value)for k in d.key_blocks] for d in (e.data.shape_keys,h.data.shape_keys)}
 # Save native eye attachment local matrices so action detachment cannot change pose.
 eyeobjs={o.name:o.matrix_basis.copy() for o in animated[6:]}
 for o in animated:
  if o.animation_data:o.animation_data.action=None
 for r in (er,hr):
  for b in r.pose.bones:b.matrix_basis=bp[r.name][b.name]
 for dat in (e.data.shape_keys,h.data.shape_keys):
  for name,value in kv[dat.name]:dat.key_blocks[name].value=value
 for n,m in eyeobjs.items():bpy.data.objects[n].matrix_basis=m
 bpy.context.view_layer.update()
 em=sum(elder_eyes(),Vector())*.5;hm=sum(hero_eyes(),Vector())*.5;ed=(hm-em).normalized();hd=-ed
 # Head on existing connected parent. Limited intentional turns; remaining angle via true eyes.
 # At response beat, Krishna glances from his lowered eyes toward Ammamma.
 eprev=angle(Eforward(),ed);hprev=angle(Hforward(),hd)
 # Lower gaze only by eye motion, retain readable face elevation and constrained yaw.
 ef=Eforward();target=Vector((ed.x,ed.y,max(ed.z,-.23))).normalized();qe=limit_q(ef,target,7.)
 if mode=='reaction':
  # Slight questioning listener lift (3° around physical side axis), not rigid repeat.
  side=ef.cross(UP).normalized();qe=Quaternion(side,math.radians(-3.0))@qe
 rotate_around_bone(er,'head',qe)
 em=sum(elder_eyes(),Vector())*.5;hm=sum(hero_eyes(),Vector())*.5
 hf=Hforward();hd=(em-hm).normalized();hq=limit_q(hf,hd,8.0);rotate_around_bone(hr,'Head',hq)
 em=sum(elder_eyes(),Vector())*.5;hm=sum(hero_eyes(),Vector())*.5
 # Actual eyeball rotations, no iris translation or fake screen-space movement.
 eyes={side:aim_eye(side,hm,10.0)for side in ('l','r')}
 # Existing hero curved eye patches retain edges. Moderate non-exaggerated upward/partner gaze.
 H['D01_D02 • gaze_right'].value=.70 if mode!='hero' else .62;H['D01_D02 • gaze_up'].value=.47 if mode!='hero' else .58
 # Slight reaction differentiation at end: affection with lifted chin and brows, not over-smiling.
 if mode=='elder':
  E['Measured jaw opening'].value*=.85;E['D01 anchored differential mouth opening'].value*=.70;E['Warm reassurance expression'].value=.52;E['Worried quiet expression'].value=.23;E['Natural eyelid blink'].value=.12
 if mode=='reaction':
  E['Warm reassurance expression'].value=.76;E['Worried quiet expression'].value=.12;E['Measured jaw opening'].value=0;E['D01 anchored differential mouth opening'].value=0
 bpy.context.view_layer.update();camqa=set_camera(mode)
 # Head/neck continuity and exact approved hand control transforms audited in pose space.
 changed=[]
 for r in (er,hr):
  for name,m in bp[r.name].items():
   if 'head'==name.lower():continue
   x=r.pose.bones[name].matrix_basis
   if max(abs(x[i][j]-m[i][j])for i in range(4)for j in range(4))>1e-6:changed.append((r.name,name))
 gap=(er.pose.bones['head'].head-er.pose.bones['neck'].tail).length*1000
 row={'frame':f,'mode':mode,'elder_head_gaze_error_deg_before':eprev,'hero_head_gaze_error_deg_before':hprev,'elder_eye_gaze_errors_before_after_and_rotation_deg':eyes,'hero_head_gaze_error_deg_after':angle(Hforward(),(sum(elder_eyes(),Vector())*.5-sum(hero_eyes(),Vector())*.5).normalized()),'head_gap_mm':gap,'changed_nonhead_pose_bones':changed,'camera':camqa};rows.append(row);print('ACTING_QA',row,flush=True)
 # Capture only target native pose channels. All other pose bases remain source-identical.
 anchors[f]={'elder_q':tuple(er.pose.bones['head'].rotation_quaternion),'hero_q':tuple(hr.pose.bones['Head'].rotation_quaternion),'eye_basis':{n:[tuple(bpy.data.objects[n].matrix_basis.decompose()[0]),tuple(bpy.data.objects[n].matrix_basis.decompose()[1]),tuple(bpy.data.objects[n].matrix_basis.decompose()[2])] for n in eyeobjs},'camera':camqa}
# Restore source actions, duplicate and explicitly overwrite edited channels on every native frame.
for obj,act in zip(animated,acts):
 if act:
  act.use_fake_user=True;obj.animation_data_create();obj.animation_data.action=act.copy();obj.animation_data.action.name=act.name+' | Reciprocal native excerpt'
frames=sorted(anchors)
def bracket(f):
 if f<=frames[0]:return anchors[frames[0]],anchors[frames[0]],0.
 for a,b in zip(frames,frames[1:]):
  if f<=b:
   u=(f-a)/(b-a);u=u*u*(3-2*u);return anchors[a],anchors[b],u
 return anchors[frames[-1]],anchors[frames[-1]],0.
def qblend(a,b,t):return Quaternion(a).slerp(Quaternion(b),t)
src=json.loads((P.parent/'conversation_visemes.json').read_text());values={(x['actor'],x['frame']):x['values'] for x in src['frames_data']}
# Use scene-specific fixed cameras from individually inspected V2 speaking/reaction samples.
def cam_from(anchor):
 c=anchors[anchor]['camera'];target=Vector(c['target']);loc=Vector(c['camera']);return loc,(target-loc).to_track_quat('-Z','Y'),c['lens']
camset={k:cam_from(n)for k,n in [('wide',15),('elder',50),('hero',146),('reaction',198)]}
for f in range(1,217):
 a,b,u=bracket(f)
 er.pose.bones['head'].location=(0,0,0);er.pose.bones['head'].rotation_quaternion=qblend(a['elder_q'],b['elder_q'],u);er.pose.bones['head'].keyframe_insert('location',frame=f);er.pose.bones['head'].keyframe_insert('rotation_quaternion',frame=f)
 hr.pose.bones['Head'].rotation_quaternion=qblend(a['hero_q'],b['hero_q'],u);hr.pose.bones['Head'].keyframe_insert('rotation_quaternion',frame=f)
 for n in a['eye_basis']:
  ob=bpy.data.objects[n];la,qa,sa=a['eye_basis'][n];lb,qb,sb=b['eye_basis'][n];ob.rotation_mode='QUATERNION';ob.location=Vector(la).lerp(Vector(lb),u);ob.rotation_quaternion=qblend(qa,qb,u);ob.scale=Vector(sa).lerp(Vector(sb),u)
  ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_quaternion',frame=f);ob.keyframe_insert('scale',frame=f)
 ev=values.get(('elder',f),[0,0,0,0,0]);jaw,round_,wide,close,dental=map(float,ev);old=min(1,jaw*1.25*(1-close*.55))
 E['Measured jaw opening'].value=old*.85;E['Measured jaw opening'].keyframe_insert('value',frame=f)
 E['D01 anchored differential mouth opening'].value=old*.70;E['D01 anchored differential mouth opening'].keyframe_insert('value',frame=f)
 if f>=192:
  # A warm response expression emerges over the last 1s, distinct from speaking.
  t=min(1,(f-192)/12);E['Warm reassurance expression'].value=.65+.11*t;E['Warm reassurance expression'].keyframe_insert('value',frame=f);E['Worried quiet expression'].value=.37-.25*t;E['Worried quiet expression'].keyframe_insert('value',frame=f)
 H['D01_D02 • gaze_right'].value=.70 if f<129 or f>191 else .62;H['D01_D02 • gaze_right'].keyframe_insert('value',frame=f);H['D01_D02 • gaze_up'].value=.47 if f<129 or f>191 else .58;H['D01_D02 • gaze_up'].keyframe_insert('value',frame=f)
 mode='wide' if f<21 else 'elder' if f<=128 else 'hero' if f<=191 else 'reaction'
 l,q,lens=camset[mode];s.camera.location=l;s.camera.rotation_mode='QUATERNION';s.camera.rotation_quaternion=q;s.camera.data.lens=lens;s.camera.keyframe_insert('location',frame=f);s.camera.keyframe_insert('rotation_quaternion',frame=f);s.camera.data.keyframe_insert('lens',frame=f)
s.frame_set(88);bpy.context.view_layer.update()
assert (er.pose.bones['head'].head-er.pose.bones['neck'].tail).length<1e-6
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Reciprocal_Acting_V2_Native_Excerpt.blend'))
(P/'reciprocal_excerpt_anchors.json').write_text(json.dumps({'anchors':anchors,'audit':rows,'excerpt_source_frames':[88,216]},indent=2))
print('EXCERPT_AUTHORED',len(anchors),flush=True)
