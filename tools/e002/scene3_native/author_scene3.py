"""Native Scene 3 staging candidate, exact source characters and physical props. No full render.
Run Blender 4.3.2 -b exact coherent standing source --python this file.
Frame 1 is episode 100s; 1200 frames at 24 fps. All new edits stay isolated.
"""
import bpy, math, json, hashlib, sys, re, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
P=Path(__file__).resolve().parent; A=P.parent; sys.path.insert(0,str(A/'motion/pour_contact'));from vessel_pose import *
from native_krishna import get_components
s=bpy.context.scene; hero=next(o for o in s.objects if o.name.endswith('animated geometry')); elder=bpy.data.objects['Lakshmi unique elderly female body']; r=bpy.data.objects['Lakshmi armature']; kr=bpy.data.objects['Krishna actual source native rig']; shirt=bpy.data.objects['Lakshmi connected fitted blouse']; cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon']; proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision'))
source_path=Path(bpy.data.filepath); source_hash=hashlib.sha256(source_path.read_bytes()).hexdigest();assert source_hash=='53ba0c9a6faeb9d0dca61b6e092e364b73519f753b4490dd903a248bc6e87302'
# Capture exact source texture-independent rig and shape-key basis hashes.
def keyhash(o):return {k.name:hashlib.sha256(np.array([v.co[:] for v in k.data],dtype='<f4').tobytes()).hexdigest()for k in o.data.shape_keys.key_blocks}
oldbasis={o.name:keyhash(o)for o in (hero,elder)}
# Exact no-sip handoff pose from approved native receipt (not the canonical-excluded sip).
with bpy.data.libraries.load(str(A/'benchmark_e002/E002_Cup_Handoff_NoSip_Benchmark_Candidate.blend'),link=False) as (src,dst):
 dst.objects=['Krishna actual source native rig','Buttermilk cup','Buttermilk inside cup']
refkr,refcup,refmilk=dst.objects
for o in (refkr,refcup,refmilk):s.collection.objects.link(o)
s.frame_set(89);bpy.context.view_layer.update();print('APPENDED_CUP_POSE',flush=True);cup_pose=basis_capture(refkr);C=refcup.matrix_world.copy();MC=refmilk.matrix_world.copy();grip_rel=(refkr.matrix_world@refkr.pose.bones['FarHand'].matrix).inverted()@C
# Keep main source object identity, use exact cup geometry & milk from source; confirm equivalent mesh sizes.
cup=bpy.data.objects['Buttermilk cup']; milk=bpy.data.objects['Buttermilk inside cup']; oldml=milk.matrix_world.copy()
assert len(cup.data.vertices)==len(refcup.data.vertices)
for o in (cup,milk):
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True
 o.animation_data_clear()
cup.matrix_world=C;milk.matrix_world=MC
for o in (refkr,refcup,refmilk):bpy.data.objects.remove(o,do_unlink=True)
# actual source map. Different native pose spans support question, handling pot, listening,
# response, then restrained approach. No arm key copied from sip. 50s exact local timeline.
anchors=[(0,198),(1.0,176),(2.75,128),(4.8,155),(6.3,198),(8.6,216),(11.333,198),(12.0,176),(14.8,129),(16.7,155),(17.567,72),(19.0,100),(21.475,128),(23.8,198),(26.5,216),(28.5,191),(30.5,198),(32.7,216),(33.667,198),(35.5,146),(37.4,191),(38.7,198),(40.5,216),(43.4,198),(46.5,216),(49.958,216)]
# Piecewise linearly retime actual coherent pose/cloth cache in lockstep. Preserve original actions.
# This is a candidate, not a claim that long holds meet natural acting.
def srcframe(t):return float(np.interp(t,[x[0]for x in anchors],[x[1]for x in anchors]))
frames=sorted(set(range(1,1201,8))|{1200}|{round(x[0]*24)+1 for x in anchors if round(x[0]*24)+1<=1200})
# only animation objects in original scene + actual mesh shape keys. Exclude camera, props, tearline special.
retimed=[]
ids=[]
for o in list(s.objects):
 if o.animation_data and o.animation_data.action and o.type!='CAMERA' and not any(k in o.name for k in ('Pouring pitcher','Pitcher lip','Pitcher handle','Churn','Buttermilk cup','Buttermilk inside cup')):ids.append(o)
 if o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.animation_data and o.data.shape_keys.animation_data.action:ids.append(o.data.shape_keys)
for id in dict.fromkeys(ids):
 old=id.animation_data.action;old.use_fake_user=True;new=bpy.data.actions.new('E002 S3 retained pose map • '+id.name);id.animation_data.action=new
 # Skip original spoken lip keys, key new exact cue-bound provisional visemes separately.
 for fc in old.fcurves:
  if id==hero.data.shape_keys and any(x in fc.data_path for x in (' • jaw',' • round',' • wide',' • close',' • dental','Actual free black yarn')):continue
  if id==elder.data.shape_keys and any(x in fc.data_path for x in ('Measured jaw','Rounded vowel','Wide vowel','Bilabial','Tongue/dental','D01 anchored differential')):continue
  if id==kr and any(('pose.bones["'+n in fc.data_path)for n in ('FarUpperArm','FarForearm','FarHand','FarDigit')):continue
  nf=new.fcurves.new(fc.data_path,index=fc.array_index);nf.keyframe_points.add(len(frames));vals=[]
  for f in frames:vals.extend((f,fc.evaluate(srcframe((f-1)/24))))
  nf.keyframe_points.foreach_set('co',vals)
  for kp in nf.keyframe_points:kp.interpolation='LINEAR'
 retimed.append(id.name)
# Exact far arm cup-holding pose. All five fingers remain in original grip; no regrip/sip.
# Body source mapping changes torso slightly; constrain vessel rigidly to the *actual* hand world pose.
for b in kr.pose.bones:
 if b.name.startswith(('FarUpperArm','FarForearm','FarHand','FarDigit')):
  b.rotation_mode='QUATERNION';b.matrix_basis=cup_pose[b.name];
  for f in (1,1200):
   for p in ('location','rotation_quaternion','scale'):b.keyframe_insert(p,frame=f)
# Native bone-parented cup uses exact source relative transform continuously, with no frame baking.
s.frame_set(1);bpy.context.view_layer.update();C1=(kr.matrix_world@kr.pose.bones['FarHand'].matrix)@grip_rel
cup.rotation_mode='QUATERNION';cup.parent=kr;cup.parent_type='BONE';cup.parent_bone='FarHand';cup.matrix_parent_inverse=Matrix.Identity(4);cup.matrix_world=C1;bpy.context.view_layer.update()
if max(abs(x-y)for row1,row2 in zip(cup.matrix_world,C1)for x,y in zip(row1,row2))>1e-5:
 # Blender bone parenting uses the bone tail, derive exact actual parent transform from current matrices.
 parent_actual=cup.matrix_world@cup.matrix_basis.inverted();cup.matrix_basis=parent_actual.inverted()@C1;bpy.context.view_layer.update()
assert max(abs(x-y)for row1,row2 in zip(cup.matrix_world,C1)for x,y in zip(row1,row2))<1e-4
milk.parent=cup;milk.matrix_parent_inverse=Matrix.Identity(4);milk.matrix_basis=C.inverted()@MC
print('RETIME_DONE',len(retimed),'native cup grip parented',flush=True)
# Original dry dialogue exact measured spans from repo verified_timing, not estimates.
cues=[('D12','hero',101.733,105.0149583333,'నన్ను చూస్తే ఆయనకి కూడా సంతోషం ఉండేదా అమ్మమ్మా?','A U U E A A I U A A O A U E A A A A','0ea502d503a3c69ae27f748daad1d9001ac3bc54a04fca35ccaf439cc7abeb1b'),('D13','hero',113.167,116.6192916667,'నాన్న ఎక్కడున్నాడో ఒక్కరోజైనా చెబుతావా?','A A E A U A O O A O A E I A E U A A','67b489b163391b88e3683e406b03635e7b0e19ca8d793dcfe381297ffaaff71b'),('D14','elder',117.567,121.474125,'సమయం వచ్చినప్పుడు నీకే తెలుస్తుంది నాయనా.','A A A A I A U U I E E U U I A A A','7abd2eb17a11c89e8880ae8c20de510330c98e9cb94aecaf02f6c04617384b7f'),('D15','narrator',121.967,128.6317083333,'ఆమె దాచింది గతాన్ని మాత్రమే కాదు; అతని ప్రాణానికి సంబంధించిన నిజాన్ని కూడా.','','d6a72db36eaeceb9a2ddc40352ffe5742012be2ec2ae5b23f532a805805e0706'),('D16','elder',135.5,138.2516666667,'నీ మీద ఆయనకి ఎప్పుడూ గర్వమే నాయనా.','I I A A A I E U U A A E A A A','dd8f1540017144308cd8b92a2aac54fee1644b0c8f797f05127d40788cc0dedb'),('D17','narrator',140.2,143.39808333335,'ఆ నల్ల ముడి ఒక తండ్రి ప్రేమను కాపాడుతోంది.','','eea51cdd1c70ab7c5d72c4334c1baf24245a8070ed41571fb4f1e1028be3821')]
vis={'A':(.72,.05,.12,0,.03),'O':(.49,.60,0,0,.02),'U':(.29,.67,.02,0,.03),'I':(.22,0,.64,0,.05),'E':(.36,0,.52,0,.07)}
face={'hero':[hero.data.shape_keys.key_blocks['D01_D02 • '+x]for x in ('jaw','round','wide','close','dental')], 'elder':[elder.data.shape_keys.key_blocks[x]for x in ('Measured jaw opening','Rounded vowel mouth','Wide vowel mouth','Bilabial lip closure','Tongue/dental mouth')]}
# Approximate syllable placement preserved as explicitly provisional: no forced alignment claimed.
for ks in face.values():
 for kb in ks:
  for f in (1,1200):kb.value=0;kb.keyframe_insert('value',frame=f)
for cue,actor,st,en,te,seq,sha in cues:
 if actor=='narrator':continue
 fs=(st-100)*24+1;fe=(en-100)*24+1;v=seq.split();idx=[]
 for f in range(max(1,round(fs)-2),min(1200,round(fe)+2)+1):
  u=(f-fs)/max(1,fe-fs);vv=(0,0,0,0,0)
  if 0<=u<=1:
   z=u*len(v);j=min(len(v)-1,int(z));p=z-j;w=math.sin(math.pi*p)**.7;vv=tuple(x*w for x in vis[v[j]])
  for kb,x in zip(face[actor],vv):kb.value=x;kb.keyframe_insert('value',frame=f)
  if actor=='elder':
   kb=elder.data.shape_keys.key_blocks['D01 anchored differential mouth opening'];kb.value=vv[0]*.55;kb.keyframe_insert('value',frame=f)
# Tightening remains on canonical right wrist original thread, not fabricated left. Actual tail local key;
# tightening ring radial correction to original loop geometry is still pending review; no physical harm claim.
for nm,tvals in [('Actual free black yarn pull',[(0,0),(21,0),(24,.65),(28,.32),(31,0),(41,0),(45,.25),(48,0)]),('Actual free black yarn settle',[(0,1),(21,1),(24,.25),(28,.7),(31,1),(46,1),(49,1)])]:
 kb=hero.data.shape_keys.key_blocks[nm]
 for t,x in tvals:kb.value=x;kb.keyframe_insert('value',frame=min(1200,round(t*24)+1))
print('FACE_CUES_DONE',flush=True)
# New traditional kitchen doorway set created using native materials, existing original set retained.
def mat(name,c,rough=.7,metal=0,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if emit:bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=emit
 return m
clay=mat('S3 terracotta stove • matte',(.36,.13,.065));soot=mat('S3 stove soot',(.025,.018,.014));aged=mat('S3 worn brass',(.38,.22,.075),.44,.65);milkmat=mat('S3 milk ivory',(.91,.84,.65),.35);wood=mat('S3 teak ladle',(.22,.09,.035));plaster=mat('S3 hearth lime mortar',(.4,.29,.18));warm=mat('S3 coal ember',(.68,.16,.025),.65,0,.7);steam=mat('S3 thin milk steam',(.72,.75,.71),.9)
def assign(o,m):o.data.materials.append(m);return o
def cube(name,xyz,dims,m,bevel=.01):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=name;o.scale=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);assign(o,m)
 if bevel:md=o.modifiers.new('rounded hand-built edges','BEVEL');md.width=bevel;md.segments=3
 return o
# Original buttermilk workstation remains a source prop; shift kitchen hearth to frame-right and preserve stool.
# Avoid old work stool occupying hearth location; hide only unrelated prior-scene props, not cloth/contact.
for o in s.objects:
 if any(o.name.startswith(x) for x in ('Buttermilk work stool','Stool leg','Traditional buttermilk churn','Churn milk surface','Churn grip','Churn wooden','Pouring pitcher','Pitcher handle','Pitcher lip')):o.hide_render=True
# Raised rural clay chulha near doorway (warm soot opening faces court), stable on floor.
base=(.405,-.695,.0)
cube('S3 plastered support plinth',(.405,-.695,.28),(.48,.42,.56),plaster,.03)
cube('S3 clay stove left wall',(.235,-.695,.59),(.12,.39,.18),clay,.025);cube('S3 clay stove right wall',(.575,-.695,.59),(.12,.39,.18),clay,.025);cube('S3 clay stove back wall',(.405,-.51,.59),(.34,.08,.18),clay,.02);cube('S3 soot recess',(.405,-.684,.54),(.24,.22,.035),soot,.012)
# Cylindrical turned earthen brass vessel with inspectable wall thickness.
def lathe(name,profile,xyz,material,n=64):
 verts=[];faces=[]
 for rr,z in profile:
  for j in range(n):a=2*math.pi*j/n;verts.append((rr*math.cos(a),rr*math.sin(a),z))
 for i in range(len(profile)-1):
  for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);o.location=xyz;assign(o,material)
 for p in mesh.polygons:p.use_smooth=True
 return o
pot=lathe('S3 brass milk vessel',[(0,0),(.08,0),(.115,.02),(.142,.08),(.145,.135),(.123,.18),(.112,.197),(.105,.197),(.115,.18),(.136,.134),(.133,.08),(.107,.028),(.07,.009),(0,.009)],(.405,-.695,.68),aged)
lid=lathe('S3 fitted trembling brass lid',[(0,.028),(.020,.027),(.054,.018),(.099,.008),(.120,.004),(.126,.001),(.124,-.002),(0,-.004)],(.405,-.695,.878),aged)
knob=lathe('S3 lid turned lifting knob',[(0,0),(.018,0),(.018,.010),(.013,.023),(.004,.026),(0,.026)],(0,0,.027),wood);knob.parent=lid
fluid=lathe('S3 milk surface inside vessel',[(0,0),(.105,0),(.105,.001),(0,.001)],(.405,-.695,.852),milkmat)
# Small visible character-safe embers below the pot.
for i in range(5):
 o=cube('S3 ember '+str(i),(.325+.036*i,-.75,.565),(.045,.075,.027),warm,.012);o.rotation_euler.z=.09*i
# authored lift/settle <=4mm, tightly constrained lid stays over mouth. During bubbling small pulses.
for f in range(1,1201,4):
 t=(f-1)/24;env=(.65 if t<11.333 else 1 if t<33.667 else .25);q=max(0,math.sin(t*math.pi*3.0)+.22*math.sin(t*math.pi*5.7));lid.location.z=.878+.0025*env*q;lid.rotation_euler=(.012*env*math.sin(t*7),.009*env*math.sin(t*9),0);lid.keyframe_insert('location',frame=f);lid.keyframe_insert('rotation_euler',frame=f)
# Pot bubbles rendered at surface only when camera can see open lip/rim; no fake stream. Small domes.
for i in range(9):
 a=i*2.39996;rr=.035+(i%3)*.023;bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.007,location=(.405+rr*math.cos(a),-.695+rr*math.sin(a),.852));o=bpy.context.object;o.name='S3 milk bubble '+str(i);assign(o,milkmat)
 for f in range(1,1201,8):
  t=(f-1)/24;g=(.15+.85*max(0,math.sin(t*3+i))**2) if 11.33<t<33.667 else .25;o.scale=(g,g,.5*g);o.location.z=.852+.005*g;o.keyframe_insert('scale',frame=f);o.keyframe_insert('location',frame=f)
# Same verified Scene 2 father portrait, packed source asset; position beside door and lamp.
portrait_path=A/'scene2_native_source/father_portrait.png'
if portrait_path.exists():
 im=bpy.data.images.load(str(portrait_path));im.pack();m=bpy.data.materials.new('S3 exact prior father portrait');m.use_nodes=True;nodes=m.node_tree.nodes;bs=nodes.get('Principled BSDF');tex=nodes.new('ShaderNodeTexImage');tex.image=im;m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.8
 # plane faces courtyard (-Y), no alpha crop; portrait actual canonical production image.
 bpy.ops.mesh.primitive_plane_add(size=1,location=(-.47,.745,1.55),rotation=(math.pi/2,0,0));p=bpy.context.object;p.name='S3 original father portrait';p.scale=(.31,.426,1);assign(p,m)
 cube('S3 portrait wooden frame backing',(-.47,.767,1.55),(.35,.025,.47),wood,.01)
 for x in (-.645,-.295):cube('S3 portrait vertical frame',(x,.73,1.55),(.025,.035,.47),wood,.005)
 for z in (1.325,1.775):cube('S3 portrait horizontal frame',(-.47,.73,z),(.35,.035,.025),wood,.005)
else: print('PORTRAIT SOURCE MISSING; no replacement generated',flush=True)
# Add doorway warm light; original courtyard lighting untouched. Light does not hide defects.
ld=bpy.data.lights.new('S3 warm hearth bounce','AREA');ld.energy=14;ld.color=(1,.55,.23);ld.shape='DISK';ld.size=.35;lo=bpy.data.objects.new('S3 warm hearth bounce',ld);s.collection.objects.link(lo);lo.location=(.40,-.76,.72);lo.rotation_euler=(0,0,0)
print('ENVIRONMENT_DONE',flush=True)
# Scene-specific eyelid / emotional head gaze. New pose changes remain candidate and are audited.
# Add deliberate gaze toward stove, then towards wrist, then towards portrait. No neck translation.
# Use exact native relative rotation and small twist, leave source garment body fixed. 
# Modify exact retimed quaternion curves in place instead of evaluating hundreds of heavy cloth frames.
s.frame_set(1);bpy.context.view_layer.update()
for rig,bn,axis,times,angles in [(r,'head',(0,0,1),[0,1.5,5,10,11.333,16.5,17.567,20.8,21.7,27,32,33.667,35.5,37.3,39.2,43.5,49.958],[8,12,7,8,8,3,2,-6,-18,-20,-12,-5,0,-4,-24,-20,-16]),(kr,'Head',(1,0,0),[0,1.733,5.02,10,11.333,16.62,17.567,20.5,22,25.5,28.64,33.667,36.5,40,43.4,46.5,49.958],[0,2,2,0,0,0,0,-3,-8,-15,-8,0,2,-6,-10,-8,0])]:
 local=rig.pose.bones[bn].matrix.to_quaternion().inverted()@Vector(axis)
 path=f'pose.bones["{bn}"].rotation_quaternion';fcs=[rig.animation_data.action.fcurves.find(path,index=i)for i in range(4)]
 if not all(fcs):continue
 for j,kp in enumerate(fcs[0].keyframe_points):
  f=kp.co.x;q=Quaternion(tuple(fc.keyframe_points[j].co.y for fc in fcs));y=float(np.interp((f-1)/24,times,angles));q=q@Quaternion(local,math.radians(y))
  for fc,v in zip(fcs,q):fc.keyframe_points[j].co.y=v
print('HEAD_GAZE_CURVES_DONE',flush=True)
# Right-thread pulse is subtle, localized near actual canonical FarForearm and not on left.
pulse_data=bpy.data.lights.new('S3 sealed thread warmth','POINT');pulse_data.color=(1,.55,.12);pulse_data.shadow_soft_size=.08;pulse=bpy.data.objects.new('S3 sealed thread warmth',pulse_data);s.collection.objects.link(pulse)
pulse.parent=kr;pulse.parent_type='BONE';pulse.parent_bone='FarForearm';pulse.matrix_parent_inverse=Matrix.Identity(4);pulse.location=(0,0,0)
for t in (0,47.9,48.4,48.9,49.4,49.958):
 env=max(0,1-abs(t-48.9)/.75);pulse_data.energy=.65*env*env;pulse_data.keyframe_insert('energy',frame=min(1200,round(t*24)+1))
# 13 motivated shot cuts, exact canonical scene boundaries. Fixed per-shot cameras, small authored push only on establishing.
# Face and prop in one shared 3D world; no detached PNG compositing.
shots=[(1,42,'S3_01 lid tremble insert',(.67,-1.23,1.13),(.405,-.695,.875),62),(43,130,'S3_02 doorway two shot',(-.75,-2.08,1.30),(-.02,-.10,1.00),31),(131,272,'S3_03 Krishna waits without sip',(-.91,-1.54,1.24),(-.33,-.12,1.13),58),(273,316,'S3_04 bubbling lid',(.66,-1.20,1.12),(.405,-.695,.86),65),(317,423,'S3_05 question profile',(-.83,-1.48,1.30),(-.30,-.10,1.20),54),(424,516,'S3_06 Ammamma reply',(.79,-1.52,1.37),(.05,-.25,1.30),62),(517,620,'S3_07 turning away two shot',(-.86,-1.73,1.25),(-.01,-.24,1.03),35),(621,688,'S3_08 right wrist thread',(-.90,-.97,1.12),(-.22,-.38,.90),68),(689,808,'S3_09 hesitation profile',(.74,-1.58,1.44),(.07,-.30,1.28),55),(809,886,'S3_10 hair touch candidate',(-.68,-1.62,1.44),(-.13,-.19,1.30),48),(887,964,'S3_11 hidden tear response',(.70,-1.55,1.40),(.06,-.29,1.30),62),(965,1060,'S3_12 portrait glance',(-.85,-1.38,1.40),(-.46,.36,1.42),40),(1061,1200,'S3_13 warm wrist pulse',(-.85,-.98,1.12),(-.22,-.38,.90),67)]
# clear old camera markers only in new source
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
for st,en,name,loc,target,lens in shots:
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.sensor_width=36;d.clip_start=.02;d.clip_end=100;s.timeline_markers.new(name,frame=st).camera=o
 if st==1:
  o.keyframe_insert('location',frame=st);o.location=Vector(loc).lerp(Vector(target),.045);o.keyframe_insert('location',frame=en)
s.camera=s.timeline_markers[0].camera
# Native editable source, not a final production approval. Audio refs-only (original source exact GitHub hashes).
for cue,actor,st,en,te,seq,sha in cues:s.timeline_markers.new(cue+' • '+te,frame=round((st-100)*24)+1)
s.frame_start=1;s.frame_end=1200;s.render.fps=24;s.render.fps_base=1;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.use_sequencer=False;s.cycles.samples=5;s.cycles.use_denoising=False
s['scope']='Scene3 native candidate; exact episode 100–150s; no final approval; hair touch contact pending; original voice refs D12–D17';s['source_sha256']=source_hash
assert oldbasis=={o.name:keyhash(o)for o in (hero,elder)}
(P/'scene3_timeline.json').write_text(json.dumps({'fps':24,'frames':1200,'episode_offset_s':100,'source_sha256':source_hash,'retimed_objects':retimed,'pose_anchors':anchors,'shots':[{'start':x[0],'end':x[1],'name':x[2],'camera':x[3],'target':x[4],'lens':x[5]}for x in shots],'cues':[{'id':c,'actor':a,'start_seconds':st,'end_seconds':en,'text_te':te,'file':f'audio/voices/E002/clips/E002_{c}.wav','sha256':sha,'qualification':'original measured timing; provisional vowel placements, not forced aligned'}for c,a,st,en,te,seq,sha in cues],'scope':'Source staging candidate; hair touch not yet authored, thread ring tightening not certified; physical and visual audit pending; no full render.'},ensure_ascii=False,indent=2))
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_S3_Kitchen_Staging_Candidate.blend'),compress=True)
print('SCENE3_SOURCE_SAVED',len(frames),len(retimed),len(shots),flush=True)
