"""E002 S2 native source candidate, exact old portrait and D07–11, no full render.
Scene-local 1200f/50s. Standing Amma and seated Krishna from coherent source.
B3 physical portrait straightening and cup-receipt splice remain explicit acceptance gates."""
import bpy,sys,math,json,numpy as np,wave,hashlib,unicodedata
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;s.frame_set(15);bpy.context.view_layer.update()
kr=bpy.data.objects['Krishna actual source native rig'];er=bpy.data.objects['Lakshmi armature'];hero=bpy.data.objects['E002 / 008 • animated geometry'];elder=bpy.data.objects['Lakshmi unique elderly female body']
K0=capture(kr);kb=basis_capture(kr);E0=capture(er);eb=basis_capture(er)
hero_mesh_sha=hashlib.sha256(np.array([v.co[:] for v in hero.data.vertices],dtype='<f4').tobytes()).hexdigest()
elder_mesh_sha=hashlib.sha256(np.array([v.co[:] for v in elder.data.vertices],dtype='<f4').tobytes()).hexdigest()
rig_rest={r.name:hashlib.sha256(np.array([list(sum([list(row)for row in b.matrix_local],[])) for b in r.data.bones],dtype='<f4').tobytes()).hexdigest()for r in (kr,er)}
fps=24;N=1200; s.frame_start=1;s.frame_end=N;s.render.fps=fps;s.render.fps_base=1
def interp(points,t):
 if t<=points[0][0]:return points[0][1]
 for (a,x),(b,y) in zip(points,points[1:]):
  if t<=b:
   u=(t-a)/(b-a);u=u*u*(3-2*u);return x*(1-u)+y*u
 return points[-1][1]
def k(t):return 1+min(1199,max(0,round(t*fps)))
# Remap coherent garment vector channels and skin pose together, a single deliberate
# absorbed listening gesture in each dramatic moment. Source facial curves replaced below.
srcanchors=[(0,15),(2,15),(6,27),(10,36),(14.63,15),(18,15),(20.9,15),(23.4,72),(26.65,128),(30,128),(32.567,15),(34.5,15),(37.2,72),(40,128),(44.4,198),(50,216)]
def srcf(f):return interp(srcanchors,(f-1)/24)
anchors=sorted(set(range(1,N+1,12))|{N}|{k(t)for t,_ in srcanchors})
def old_action(dat):
 a=dat.animation_data.action if dat.animation_data else None
 if a:a.use_fake_user=True
 return a
def retime(dat):
 a=old_action(dat)
 if not a:return
 b=a.copy();b.name='E002 Scene2 coherent source timing | '+dat.name;dat.animation_data.action=b
 for fc,orig in zip(b.fcurves,a.fcurves):
  vals=[orig.evaluate(srcf(f))for f in anchors];fc.keyframe_points.clear();fc.keyframe_points.add(len(vals));coords=np.array(list(zip(anchors,vals)),dtype=np.float32).ravel();fc.keyframe_points.foreach_set('co',coords)
  for p in fc.keyframe_points:p.interpolation='LINEAR'
  fc.update()
# Keep original rig and corrective mesh keys, retime their exact authored channels.
for o in list(s.objects):
 if o.type=='CAMERA':continue
 if o==kr:
  # Krishna body rest is exact approved f15; new arm and head keyed below.
  old_action(o);o.animation_data_clear();restore(kr,kb);continue
 if o==er or o.name.startswith(('r warm iris','l warm iris','r pupil','l pupil','Lakshmi upper lid','Lakshmi lower lid','Lakshmi final cheek')):
  retime(o)
 if o.type=='MESH' and o.data.shape_keys and o not in (hero,elder):
  retime(o.data.shape_keys)
# Clear inherited voice expressions but keep source shape data and old actions.
for o in (hero,elder):
 keys=o.data.shape_keys;old_action(keys);keys.animation_data_clear()
 for h in keys.key_blocks:
  if h.name!='Basis':h.value=0
# Native scene prop construction. Exact inherited portrait raster preserved untouched and packed.
def mat(n,c,rough=.85,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
wood=mat('Scene2 shrine old teak',(.15,.062,.025));edge=mat('Worn teak edge',(.31,.14,.058));paper=mat('Faded painted hand umber',(.45,.22,.084));paper_hi=mat('Faded painted hand light',(.63,.37,.18));ink=mat('Old handpaint contour',(.11,.046,.024));clay=mat('Oil lamp terracotta',(.30,.11,.043));gold=mat('Lamp aged rim',(.44,.24,.07),.6,.12)
def cube(n,loc,dim,m,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0));o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);o.parent=parent;o.location=loc;bev=o.modifiers.new('soft handcrafted edge','BEVEL');bev.width=.003;bev.segments=2;o.modifiers.new('weighted surface normals','WEIGHTED_NORMAL');return o
# Compact independent shrine stand, just beyond original cup/pitcher stool. No movement of original set.
base=Vector((.535,-.48,.645));stand=cube('Scene2 heirloom portrait stand top',(.535,-.48,.61),(.30,.29,.07),wood)
for dx in [-.115,.115]:
 for dy in [-.105,.105]:cube('Scene2 shrine wooden leg',(.535+dx,-.48+dy,.285),(.037,.037,.57),wood)
for dy in [-.11,.11]:cube('Scene2 shrine crossbrace',(.535,-.48+dy,.35),(.23,.026,.04),edge)
root=bpy.data.objects.new('Scene2 father shrine frame pivot',None);s.collection.objects.link(root);root.location=base;root.rotation_mode='XYZ';root.rotation_euler=(math.radians(-7),0,math.radians(-60))
W=.258;H=.355
back=cube('Scene2 father portrait backing',(0,0,H/2),(W+.032,.025,H+.023),wood,root)
for dx in (-(W+.018)/2,(W+.018)/2):cube('Scene2 teak frame vertical',(dx,-.019,H/2),(.018,.023,H+.03),edge,root)
for z in (0,H):cube('Scene2 teak frame horizontal',(0,-.019,z),(W+.034,.023,.018),edge,root)
# Flat native mesh image plane with original texture and exact UV.
me=bpy.data.meshes.new('Scene2 original painting UV mesh');me.from_pydata([(-W/2,-.017,0),(W/2,-.017,0),(W/2,-.017,H),(-W/2,-.017,H)],[],[(0,1,2,3)]);me.update();uv=me.uv_layers.new();uvs=[(0,0),(1,0),(1,1),(0,1)]
for l in me.loops:uv.data[l.index].uv=uvs[l.vertex_index]
o=bpy.data.objects.new('Exact inherited father portrait painting',me);s.collection.objects.link(o);o.parent=root
im=bpy.data.images.load(str(P/'father_portrait.png'));im.pack();pm=bpy.data.materials.new('Exact father painting matte pigment');pm.use_nodes=True;nt=pm.node_tree;sh=nt.nodes.get('Principled BSDF');sh.inputs['Roughness'].default_value=.98;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;nt.links.new(tex.outputs['Color'],sh.inputs['Base Color']);o.data.materials.append(pm)
# Original bust image has no hands. Retain original face and body raster, add a small painted
# palm overlay confined to the lower torso, using editable flat hand-shaped vector geometry.
def paintpoly(n,pts,m,plane=-.0179):
 me=bpy.data.meshes.new(n);me.from_pydata([(x,plane,z)for x,z in pts],[],[tuple(range(len(pts)))]);me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.parent=root;ob.data.materials.append(m);return ob
# Gloved? no: bare weathered hand with a sleeve cuff at his right wrist; no added lore or new thread.
sil=[(.100,.021),(.079,.022),(.057,.030),(.035,.040),(.013,.045),(-.012,.055),(-.035,.068),(-.047,.078),(-.045,.086),(-.032,.087),(-.012,.082),(-.036,.095),(-.036,.103),(-.025,.107),(.003,.094),(.021,.091),(.009,.109),(.017,.117),(.032,.110),(.054,.091),(.069,.078),(.101,.063)]
paintpoly('Candidate painted father hand dark contour',sil,ink)
cx=sum(x for x,z in sil)/len(sil);cz=sum(z for x,z in sil)/len(sil);paintpoly('Candidate painted father hand warm pigment',[(cx+(x-cx)*.94,cz+(z-cz)*.92)for x,z in sil],paper_hi,-.0182)
# Thin crease ribbons as drawn brush lines, not floating prop.
for i,(x,z,dx,dz) in enumerate([(-.029,.096,.055,-.022),(-.028,.080,.060,-.026),(.010,.108,.039,-.027),(.036,.059,.022,-.011)]):
 paintpoly('Portrait finger brush line '+str(i),[(x,z),(x+dx,z+dz),(x+dx,z+dz-.0016),(x,z-.0016)],paper,-.01845)
paintpoly('Original-style sleeve edge over painted wrist',[(.098,.020),(.120,.013),(.128,.055),(.101,.066)],ink,-.01855)
# Attached back stay touches stand rather than floating frame.
stay=cube('Portrait wooden rear stay',(.535,-.407,.793),(.016,.018,.30),wood);stay.rotation_euler.x=math.radians(-18)
def lathe(n,loc,profile,m):
 vs=[];faces=[];segments=36
 for z,r in profile:
  for j in range(segments):
   a=2*math.pi*j/segments;vs.append((r*math.cos(a),r*math.sin(a),z))
 for i in range(len(profile)-1):
  for j in range(segments):faces.append((i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j))
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],faces);me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.location=loc;ob.data.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return ob
lamp=(.45,-.57,.645);lathe('Scene2 small clay diya',lamp,[(0,.018),(.006,.032),(.014,.048),(.027,.042),(.024,.037),(.010,.025),(.007,.012)],clay)
lathe('Scene2 diya oil dark reservoir',lamp,[(.012,.001),(.020,.031),(.020,.001)],gold)
# Original light only, no music. Small flame geometry supports visual motif.
flame_m=mat('Scene2 warm wick flame pigment',(1.,.32,.035),.3);p=flame_m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1.,.19,.025,1);p.inputs['Emission Strength'].default_value=2.8
flame=lathe('Scene2 small wick flame',(.45,-.57,.67),[(0,.003),(.009,.009),(.022,.005),(.04,.0007)],flame_m)
l=bpy.data.lights.new('Scene2 small warm diya glow','POINT');l.energy=3;l.color=(1.,.42,.14);l.shadow_soft_size=.018;lo=bpy.data.objects.new(l.name,l);s.collection.objects.link(lo);lo.location=(.45,-.57,.705)
# Native actor comparisons and thread reach from tested actual fixed-length IK targets.
probe=json.loads((P/'thread_touch_probe.json').read_text());rp=probe['far'];nr=probe['valid'][0]
FH=Quaternion(rp['q']).to_matrix().to_4x4();FH.translation=Vector(rp['wrist']);NH=Quaternion(nr['q']).to_matrix().to_4x4();NH.translation=Vector(nr['wrist'])
far_curve=[(0,0),(2.7,0),(4.1,.5),(5.1,1),(11.9,1),(13.4,.1),(14.3,0),(16.1,0),(17.5,1),(29.5,1),(31.6,0),(50,0)]
near_curve=[(0,0),(16.4,0),(18.4,1),(26.4,1),(29.0,.7),(30.1,0),(50,0)]
# Distinct source event-driven head pose. No arbitrary cyclic bob.
pitch=[(0,2),(2,4),(4.9,17),(8.5,22),(10.6,24),(13.0,10),(14.6,0),(17.4,19),(20.0,7),(26.8,18),(29.5,24),(32.0,5),(35.0,7),(39,3),(43.5,12),(50,8)]
yaw=[(0,0),(2,6),(5,-8),(10,-10),(13.5,2),(17.5,-8),(20.5,4),(24.5,1),(29,-9),(32.5,1),(38.5,0),(44.5,-6),(50,0)]
native_rows=[]
def set_basis_chans(r,f):
 for b in r.pose.bones:
  b.rotation_mode='QUATERNION'
  for prop in ('location','rotation_quaternion','scale'):b.keyframe_insert(prop,frame=f)
# Preserve hand-specific original basis and create true motion path; sample every 6 native frames.
poseframes=sorted(set(range(1,N+1,6))|{N}|{k(t)for t,_ in (far_curve+near_curve+pitch+yaw)})
for f in poseframes:
 t=(f-1)/fps;s.frame_set(f);restore(kr,kb)
 b=kr.pose.bones['Head'];base_q=b.rotation_quaternion.copy();base_world=b.matrix.to_quaternion()
 q=Quaternion(Vector((0,0,1)),math.radians(interp(yaw,t)))@Quaternion(Vector((.45,.89,0)).normalized(),math.radians(interp(pitch,t)))
 b.rotation_quaternion=(base_q@base_world.inverted()@q@base_world).normalized()
 u=interp(far_curve,t);v=interp(near_curve,t);wfar=None;wnear=None
 if u>1e-5:
  M=lerp_matrix(K0['FarHand'],FH,u);A=solve_arm(kr,'Far',M,K0,limit=55)
  if A:apply_absolute(kr,A[0]);wfar=A[1]
  else:raise RuntimeError(('far pose unresolved',f,t,u))
 if v>1e-5:
  M=lerp_matrix(K0['NearHand'],NH,v);A=solve_arm(kr,'Near',M,K0,limit=55)
  if A:apply_absolute(kr,A[0]);wnear=A[1]
  else:raise RuntimeError(('near pose unresolved',f,t,v))
 set_basis_chans(kr,f)
 native_rows.append({'frame':f,'episode_s':50+t,'far':u,'near':v,'far_wrist_deg':wfar,'near_wrist_deg':wnear})
 if f%120<6:print('NATIVE S2 pose',f,flush=True)
if kr.animation_data and kr.animation_data.action:kr.animation_data.action.name='E002 S2 scene-specific seated attention and right wrist interaction'
for fc in kr.animation_data.action.fcurves:
 for p in fc.keyframe_points:p.interpolation='LINEAR'
# Exact native dialogue audio. Cue IDs/source sample positions and SHA from verified GitHub master.
cues=[
 ('D07','hero',2499215,'e4d4697fe9cfa15e6ff8e4d2fa01f087383f760031d71ede343ee621b4a968dc','అందరికీ వాళ్ల నాన్నల గురించి తెలుసు. నాకు ఈ బొమ్మ మాత్రమే ఉంది.'),
 ('D08','hero',3209615,'5876ec4a81e0aaddbd42511884ba43dc1a8c0cc1d415701fec08a53a043ce10a','నాన్న కూడా ఇలాగే ముడి వేసేవాడా?'),
 ('D09','elder',3403200,'ceb70f80f1a171dd8c0d0a3fd3d51a2700c865dde05092e370b2e9f6410a9ea3','నీ నాన్నకి మాటలకన్నా చేతలే ఎక్కువ. ముందు మజ్జిగ తాగు.'),
 ('D10','elder',4065600,'64ac13889bef0dca65ccb7310c9592620d3f1233a4bdf0a3b665783336a3dcd5','నీ నాన్న నీ కోసం చేసినది ఒక రోజు అర్థమవుతుంది.'),
 ('D11','hero',4353600,'4ecbdca844a58750c5317ba6e16ff4bd8746e87ba1f422626984b228dbfed8f0','నా వల్ల ఆయన దూరంగా వెళ్లిపోయాడా?')]
fs=48000;pcm=np.zeros(50*fs,np.int16);info=[];active={}
def graphemes(text):
 # native Telugu grapheme clusters; duration subdivision is explicitly provisional.
 out=[]
 for c in text:
  if c.isspace() or c in '.?,!':continue
  if unicodedata.combining(c) or '\u0c3e'<=c<='\u0c56':
   if out:out[-1]+=c
  else:out.append(c)
 return out
for id,actor,start,sha,tx in cues:
 file=P/f'E002_{id}.wav';assert hashlib.sha256(file.read_bytes()).hexdigest()==sha
 with wave.open(str(file),'rb') as w:
  assert w.getframerate()==fs and w.getnchannels()==1 and w.getsampwidth()==2
  a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').copy()
 i=start-50*fs;pcm[i:i+len(a)]=a
 info.append({'cue':id,'actor':actor,'local_start_sample':i,'local_end_sample':i+len(a),'source_sha256':sha,'text_te':tx})
 seg=graphemes(tx);win=2000;peak=max(300,np.percentile(np.abs(a),90))
 for f in range(1,N+1):
  p=(f-1)*win-i
  if p+win<0 or p>=len(a):continue
  lo=max(0,p);hi=min(len(a),p+win)
  rms=float(np.sqrt(np.mean(a[lo:hi].astype(float)**2)) if hi>lo else 0)
  env=np.clip(rms/(peak*.7),0,1);frac=np.clip((p+win/2)/max(1,len(a)),0,.9999);idx=int(frac*len(seg));g=seg[idx]
  roundv=any(c in g for c in 'ఒఓఔొోౌఉఊుూ');wide=any(c in g for c in 'ఇఈఎఏిీెే');bilab=any(c in g for c in 'పబమభఫ');dental=any(c in g for c in 'తదనటడలళ')
  # Speech energy gates a provisional grapheme-timed mouth, leaving genuine recorded pauses closed.
  active[(actor,f)]=(float(.60*env),float(.62*env if roundv else 0),float(.57*env if wide else 0),float(.40*env if bilab else 0),float(.31*env if dental else 0))
out=P/'E002_S2_Original_50s_PCM.wav'
with wave.open(str(out),'wb')as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(fs);w.writeframes(pcm.astype('<i2').tobytes())
# Facial keys from existing hero and elder geometry; dialogue alignment is draft, not forced-aligned.
hk=hero.data.shape_keys.key_blocks;ek=elder.data.shape_keys.key_blocks
def pulse(t,centers):
 return max([max(0,1-abs(t-c)/.14)**2 for c in centers]or[0])
for f in range(1,N+1,2):
 t=(f-1)/24;hv=active.get(('hero',f),(0,0,0,0,0));ev=active.get(('elder',f),(0,0,0,0,0))
 for ka,w in zip(['jaw','round','wide','close','dental'],hv):h=hk['D01_D02 • '+ka];h.value=w;h.keyframe_insert('value',frame=f)
 for ka,w in zip(['Measured jaw opening','Rounded vowel mouth','Wide vowel mouth','Bilabial lip closure','Tongue/dental mouth'],ev):h=ek[ka];h.value=w;h.keyframe_insert('value',frame=f)
 h=ek.get('D01 anchored differential mouth opening')
 if h:h.value=ev[0]*.75;h.keyframe_insert('value',frame=f)
 he={'sad':interp([(0,.4),(2.0,.5),(9.5,.85),(16.7,.5),(20,.65),(32,.75),(40,.85),(44.5,.95),(50,.6)],t),'blink':pulse(t,[1.2,8.9,13.3,18.6,28.2,36.4,43.5,49.0]),'gaze_right':interp([(0,.4),(2,.7),(5,.3),(10,0),(15,.6),(20,.3),(28,0),(34,.5),(45,.1),(50,.3)],t),'gaze_left':.0,'gaze_up':.0,'gaze_down':.7*interp(far_curve,t)}
 for ka,w in he.items():h=hk['D01_D02 • '+ka];h.value=w;h.keyframe_insert('value',frame=f)
 ee={'Natural eyelid blink':pulse(t,[1.8,7.6,15.5,20.6,26.8,33.2,39.8,47.6]),'Worried quiet expression':interp([(0,.32),(10,.5),(19,.75),(23,.7),(35,.5),(40,.7),(45,.75),(50,.56)],t),'Warm reassurance expression':interp([(0,.16),(15,.08),(23,.24),(35,.45),(40,.25),(48,.2),(50,.18)],t),'Protective warning expression':0}
 for ka,w in ee.items():h=ek[ka];h.value=w;h.keyframe_insert('value',frame=f)
for o in (hero,elder):
 a=o.data.shape_keys.animation_data.action;a.name='E002 S2 provisional grapheme/energy viseme '+o.name
 for fc in a.fcurves:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
# Camera: shots authored scene-wide, all original spatial staging shared. No actor duplicate.
cam=s.camera;old_action(cam);cam.animation_data_clear();old_action(cam.data);cam.data.animation_data_clear();cam.rotation_mode='QUATERNION';cam.data.sensor_fit='VERTICAL'
# Camera target positions, location offsets and lens lengths. Native actual frame cuts.
views=[
 (0,1.8,(.49,-.52,.86),(-.48,-.65,.14),45, (.43,-.50,.90)),
 (1.8,2.3,(-.31,-.18,1.12),(-.30,-1.43,.25),42,(-.31,-.16,1.18)),
 (2.3,5.2,(-.32,-.16,1.22),(-.24,-1.18,.14),52,(-.32,-.17,1.19)),
 (5.2,9.65,(-.18,-.31,1.06),(-.72,-1.65,.28),34,(-.23,-.30,1.07)),
 (9.65,12.55,(-.35,-.36,.90),(-.36,-.49,.27),54,(-.34,-.36,.91)),
 (12.55,14.63,(-.30,-.16,1.23),(-.26,-1.12,.12),52,(-.29,-.17,1.23)),
 (14.63,16.8,(.53,-.48,.86),(-.46,-.63,.13),47,(.50,-.48,.89)),
 (16.8,20.8,(-.32,-.19,1.13),(-.36,-1.25,.15),47,(-.32,-.19,1.10)),
 (20.8,26.7,(.035,-.32,1.30),(-.35,-1.05,.06),55,(.035,-.32,1.30)),
 (26.7,30.45,(-.31,-.35,.89),(-.27,-.52,.25),55,(-.33,-.35,.89)),
 (30.45,32.567,(-.15,-.25,1.10),(-.77,-1.60,.27),34,(-.15,-.25,1.10)),
 (32.567,34.7,(.53,-.49,.88),(-.48,-.68,.15),48,(.52,-.48,.90)),
 (34.7,40.55,(.035,-.31,1.28),(-.40,-1.05,.12),54,(.032,-.31,1.30)),
 (40.55,44.6,(-.32,-.17,1.21),(-.30,-1.13,.14),53,(-.31,-.18,1.21)),
 (44.6,50,(-.16,-.30,.97),(-.68,-1.37,.30),35,(-.17,-.33,.96))]
shotlist=[]
for idx,(start,end,tar,off,lens,tar2) in enumerate(views):
 a=k(start);b=min(N,k(end)-1 if idx<len(views)-1 else N)
 if b<a:b=a
 for f,u in [(a,0),(b,1)]:
  target=Vector(tar).lerp(Vector(tar2),u);cam.location=target+Vector(off)*(1-.015*u);cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens+.6*u
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
 shotlist.append({'id':f'S2_shot_{idx+1:02}','first':a,'last':b,'time_s':[50+start,50+end],'lens':lens,'camera_target':tar,'end_target':tar2})
for dat in (cam,cam.data):
 for fc in dat.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
  # Last frame of each shot held until immediate next frame; no accidental interpolation across cut.
# Exact VSE sound strip only. Clear old opening audio in isolated copy.
seq=s.sequence_editor_create()
for x in list(seq.sequences):seq.sequences.remove(x)
snd=seq.sequences.new_sound('E002 exact native D07–D11 50s PCM',str(out),1,1);snd.sound.pack()
s.render.use_sequencer=False
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
for n,t in [('S2 B1 portrait and comparison',0),('S2 B2 question and response',14.633),('S2 B3 portrait touch and handoff',32.567),('HANDOFF EXTERNAL NATIVE SOURCE REQUIRED',44.6)]:s.timeline_markers.new(n,frame=k(t))
for x in info:s.timeline_markers.new(x['cue']+' exact audio',frame=k(x['local_start_sample']/fs))
s['source_scope']='E002 Scene2 50–100s; native staging and source animation candidate. B3 portrait straightening physical contact/handoff splice NOT YET ACCEPTED. D07–11 original exact PCM; provisional grapheme/energy visemes, not forced alignment; no final claim.'
s['portrait_source']='Existing scene2 father portrait Git blob ee5f9fea19f4e8303902ee7685480400336a3409; authored lower painted-hand overlay native draft; original face not edited.'
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=5;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.use_persistent_data=True
s.frame_set(k(8));bpy.context.view_layer.update();assert hashlib.sha256(np.array([v.co[:]for v in hero.data.vertices],dtype='<f4').tobytes()).hexdigest()==hero_mesh_sha;assert hashlib.sha256(np.array([v.co[:]for v in elder.data.vertices],dtype='<f4').tobytes()).hexdigest()==elder_mesh_sha
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Scene2_Portrait_Narrative_Source_CANDIDATE.blend'),compress=True)
(P/'scene2_author_receipt.json').write_text(json.dumps({'actor_mesh_basis_sha256':{'hero':hero_mesh_sha,'elder':elder_mesh_sha},'rig_rest_sha':rig_rest,'pose_rows':native_rows,'shots':shotlist,'audio':info,'audio_master_sha':hashlib.sha256(out.read_bytes()).hexdigest(),'duration_s':50,'fps':24,'source_scope':'candidate, unapproved B3 physical straighten/handoff and lipsync'},indent=2))
print('SOURCE_SAVED',flush=True)
