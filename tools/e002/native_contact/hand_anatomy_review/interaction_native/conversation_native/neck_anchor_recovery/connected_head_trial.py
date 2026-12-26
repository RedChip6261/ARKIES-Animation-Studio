"""Independent sample-only attempt to repair downward gaze and restrained expression.
Do not use as animation until static review; source identity and approved rest geometry preserved."""
import bpy,math,sys,json,hashlib,numpy as np
from mathutils import Vector,Quaternion,Matrix
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent.parent))
from native_krishna import get_components
s=bpy.context.scene;hr=bpy.data.objects['Krishna actual source native rig'];er=bpy.data.objects['Lakshmi armature'];h=bpy.data.objects['E002 / 008 • animated geometry'];e=bpy.data.objects['Lakshmi unique elderly female body']
H=h.data.shape_keys.key_blocks;E=e.data.shape_keys.key_blocks;ex=get_components(h,'01 krishna / expression');hb=np.array([v.co[:]for v in H['Basis'].data]);hright=hb[ex[0]].mean(0)-hb[ex[6]].mean(0);hright[2]=0;hright/=np.linalg.norm(hright);hforward=np.cross(hright,[0,0,1])
WUP=Vector((0,0,1))
def transform(r,n):
 b=r.pose.bones[n];return r.matrix_world@b.matrix@b.bone.matrix_local.inverted()
def center(obj):return sum((obj.matrix_world@v.co for v in obj.data.vertices),Vector((0,0,0)))/len(obj.data.vertices)
def hero_eyes():
 T=transform(hr,'Head');return [T@Vector(hb[x].mean(0))for x in (ex[0],ex[6])]
def elder_eyes():return [center(bpy.data.objects[f'{x} original eyeball'])for x in ('l','r')]
def elder_forward():
 c=sum(elder_eyes(),Vector((0,0,0)))*.5;p=(center(bpy.data.objects['l pupil'])+center(bpy.data.objects['r pupil']))*.5
 return (p-c).normalized()
def world_delta(r,n,q):
 pb=r.pose.bones[n];mw=r.matrix_world@pb.matrix;new=q.to_matrix().to_4x4()@mw;new.translation=mw.translation;pb.matrix=r.matrix_world.inverted()@new;bpy.context.view_layer.update()
def face_basis(forward,right_hint):
 f=forward.normalized();rr=(right_hint-f*right_hint.dot(f)).normalized();u=rr.cross(f).normalized()
 if u.dot(WUP)<0:rr=-rr;u=-u
 return Matrix((rr,f,u)).transposed()
def yawpitch(v):return math.atan2(v.y,v.x),math.asin(max(-1,min(1,v.z/v.length)))
def aim(r,n,es,forward,target,yawmax,pitch_cap,rollfix=1.):
 mid=sum(es,Vector((0,0,0)))*.5;current=forward.normalized();delta=(target-mid).normalized();cy,cp=yawpitch(current);ty,tp=yawpitch(delta);y=(ty-cy+math.pi)%(2*math.pi)-math.pi;y=max(-math.radians(yawmax),min(math.radians(yawmax),y));p=max(-math.radians(pitch_cap),min(math.radians(pitch_cap),tp));desired=Vector((math.cos(cy+y)*math.cos(p),math.sin(cy+y)*math.cos(p),math.sin(p)))
 B=face_basis(current,es[0]-es[1]);D=face_basis(desired,desired.cross(WUP));q=(D@B.inverted()).to_quaternion();world_delta(r,n,q)
 return {'current_yaw_pitch':[round(math.degrees(cy),2),round(math.degrees(cp),2)],'requested_target_yaw_pitch':[round(math.degrees(ty),2),round(math.degrees(tp),2)],'desired_yaw_pitch':[round(math.degrees(cy+y),2),round(math.degrees(p),2)],'correction_deg':round(math.degrees(q.angle),2)}
# Use an extra correction key, never edit original elder shapes or approved body.
B=np.array([v.co[:] for v in E['Basis'].data]);J=np.array([v.co[:]for v in E['Measured jaw opening'].data])-B;W=np.array([v.co[:]for v in E['Wide vowel mouth'].data])-B;D=J*1.30-W*.05
new=e.shape_key_add(name='B proof only • visible elder open mouth corrective',from_mix=False);new.data.foreach_set('co',np.asarray(B+D,dtype=np.float32).ravel());new.slider_min=0;new.slider_max=1.0
# No source geometry changes other than local new shape. The older neck posture remains in the original actions.
print('elder keys',[(k.name,round(float(np.max(np.linalg.norm(np.array([v.co[:]for v in k.data])-B,axis=1))*1000),3))for k in E],flush=True)
print('elder bones',list(er.pose.bones.keys()),flush=True)
print('elder material',[(i,m.name)for i,m in enumerate(e.data.materials)],flush=True)
# Local post-skin correction only. Select actual neck band using rest skeleton axis,
# smoothly weighted across central skin; exclude face above head connection and torso below neck base.
nb=er.data.bones['neck'];A=e.matrix_world.inverted()@er.matrix_world@nb.head_local;Z=e.matrix_world.inverted()@er.matrix_world@nb.tail_local;vec=np.array(Z-A);length=float(np.linalg.norm(vec));ax=vec/length;d=B-np.array(A);t=d@ax/length;rad=np.linalg.norm(d-((d@ax)[:,None]*ax),axis=1)
ng=e.vertex_groups.get('neck');hg=e.vertex_groups.get('head');sg=e.vertex_groups.get('spine-1')
weights=np.zeros((len(B),3));ids=[ng.index,hg.index,sg.index]
for v in e.data.vertices:
 for w in v.groups:
  if w.group in ids:weights[v.index,ids.index(w.group)]=w.weight
# Genuine blended neck region, distance from skeletal axis and influence both required.
def smooth(a,b,x):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
mask=smooth(-.15,.20,t)*smooth(1.16,.78,t)*smooth(.090,.055,rad)*np.clip(weights[:,0]*1.65+weights[:,1]*.2+weights[:,2]*.2,0,1)
ix=np.where(mask>1e-4)[0];assert len(ix)>20,('neck selection insufficient',len(ix),length, np.min(t),np.max(t))
vg=e.vertex_groups.new(name='D01 B trial • local neck corrective only')
for i in ix:vg.add([int(i)],float(mask[i]),'REPLACE')

edges=np.array([x.vertices[:] for x in e.data.edges]);active=(mask[edges[:,0]]>.2)&(mask[edges[:,1]]>.2);ee=edges[active];base_edges=np.linalg.norm(B[ee[:,0]]-B[ee[:,1]],axis=1)
def evaluated():
 bpy.context.view_layer.update();ob=e.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ob.to_mesh();v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);ob.to_mesh_clear();return v.reshape(-1,3).astype(np.float64)
def strain(v):
 vr=np.linalg.norm(v[ee[:,0]]-v[ee[:,1]],axis=1)/np.maximum(base_edges,1e-7);return dict(edges=len(ee),median=round(float(np.median(vr)),5),p95=round(float(np.percentile(vr,95)),5),max=round(float(vr.max()),5),p05=round(float(np.percentile(vr,5)),5))
print('Neck local select',len(ix),'bone length',length,'group weights remain normalized original',flush=True)
# Renderer identical low-res native source pipeline.
s.render.use_sequencer=False;s.render.resolution_x=240;s.render.resolution_y=426;s.cycles.samples=6;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();L=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.25;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;L.new(rl.outputs['Normal'],mix.inputs[1]);L.new(rl.outputs['DiffCol'],mix.inputs[2]);L.new(mix.outputs[0],b.inputs['Determinator']);L.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');L.new(b.outputs['Image'],o.inputs['Image'])
light=bpy.data.lights.new('Elder dialogue cheek bounce','AREA');light.energy=7;light.shape='DISK';light.size=.85;light.color=(1.,.92,.82);lo=bpy.data.objects.new('Elder dialogue cheek bounce',light);s.collection.objects.link(lo);lo.location=(-.9,-.35,1.65);lo.rotation_euler=(Vector((-.065,-.36,1.30))-lo.location).to_track_quat('-Z','Y').to_euler()
out=P/'connected_head_stills';out.mkdir(exist_ok=True);cam=s.camera
# Restore native original animation values for each independent sample and reorient both actors.
# Neck takes partial yaw load; no torso/limb movement introduced before collision review.
rows=[]
# Temporarily detach evaluated actions, otherwise Blender render re-evaluates them and overrides the trial pose.
animated=[hr,er,h.data.shape_keys,e.data.shape_keys,cam,cam.data]+[bpy.data.objects[f'{side} {kind}'] for side in ('l','r') for kind in ('pupil','warm iris')]
actions=[a.animation_data.action if a.animation_data else None for a in animated]
for f,mode,talk in [(50,'elder','elder'),(198,'elder','listen')]:
 for a,act in zip(animated,actions):
  if act:a.animation_data_create();a.animation_data.action=act

 s.frame_set(f);bpy.context.view_layer.update()
 bp={r.name:{b.name:b.matrix_basis.copy()for b in r.pose.bones}for r in (hr,er)};kv={id(dat):[(k.name,k.value)for k in dat.key_blocks]for dat in (h.data.shape_keys,e.data.shape_keys)}
 for a in animated:
  if a.animation_data:a.animation_data.action=None
 for r in (hr,er):
  for pb in r.pose.bones:pb.matrix_basis=bp[r.name][pb.name]
 for dat in (h.data.shape_keys,e.data.shape_keys):
  for name,val in kv[id(dat)]:dat.key_blocks[name].value=val
 bpy.context.view_layer.update()
 before=evaluated(); approved_head_translation=tuple(er.pose.bones['head'].location); er.pose.bones['head'].location=(0,0,0); bpy.context.view_layer.update(); neutral=evaluated();
 es=elder_eyes();hs=hero_eyes();emid=sum(es,Vector((0,0,0)))*.5;hmid=sum(hs,Vector((0,0,0)))*.5
 # Apply 15 degrees upper neck yaw toward Krishna then control head directly. This keeps shoulders and approved hands unchanged.
 cy,_=yawpitch(elder_forward());ty,_=yawpitch((hmid-emid).normalized());dy=(ty-cy+math.pi)%(2*math.pi)-math.pi;ny=max(-math.radians(14),min(math.radians(14),dy*.30))
 if False:
  ef0=elder_forward();side=ef0.cross(WUP).normalized();world_delta(er,'neck',Quaternion(WUP,ny)@Quaternion(side,math.radians(7)))
 es=elder_eyes();hs=hero_eyes();ef=elder_forward();hmid=sum(hs,Vector((0,0,0)))*.5
 # Aim near partner eye height but keep head less bowed than true downward eye angle; iris tracking takes remaining angle.
 # Head remains angled toward the partner, with natural eye-led rather than maximal neck twist.
 em=sum(es,Vector((0,0,0)))*.5;lead=Quaternion(WUP,math.radians(13))@(hmid-em);ela=aim(er,'head',es,ef,em+lead,38,14)
 emid=sum(elder_eyes(),Vector((0,0,0)))*.5;hs=hero_eyes();hf=(transform(hr,'Head').to_3x3()@Vector(hforward)).normalized()
 hla=aim(hr,'Head',hs,hf,emid,25,12)
 hmid=sum(hero_eyes(),Vector((0,0,0)))*.5
 for side in ('l','r'):
  eb=bpy.data.objects[f'{side} original eyeball'];cen=center(eb);pup=bpy.data.objects[f'{side} pupil'];cur=center(pup)-cen;desired=(hmid-cen).normalized();u=cur.normalized();tang=desired-u*desired.dot(u);delta=tang*.0034
  if delta.length>.0018:delta=delta.normalized()*.0018
  for typ in ('pupil','warm iris'):
   ob=bpy.data.objects[f'{side} {typ}'];wm=ob.matrix_world.copy();wm.translation+=delta;ob.matrix_world=wm
 bpy.context.view_layer.update()
 # Emotions and visemes isolated; old source keys/data unchanged. The extra key only supports larger open vowels.
 for k in ['Measured jaw opening','Rounded vowel mouth','Wide vowel mouth','Bilabial lip closure','Tongue/dental mouth','Natural eyelid blink','Worried quiet expression','Warm reassurance expression','Protective warning expression']:E[k].value=0
 for k in H:
  if k.name.startswith('D01_D02 • '):k.value=0
 if talk=='elder':
  E['Measured jaw opening'].value=1.;new.value=.35;E['Wide vowel mouth'].value=.52;E['Warm reassurance expression'].value=.70;E['Worried quiet expression'].value=.35
  H['D01_D02 • sad'].value=.38;H['D01_D02 • gaze_right'].value=.72;H['D01_D02 • gaze_up'].value=.30
 elif talk=='hero':
  new.value=0;E['Warm reassurance expression'].value=.50;E['Worried quiet expression'].value=.60
  H['D01_D02 • jaw'].value=.75;H['D01_D02 • wide'].value=.38;H['D01_D02 • sad'].value=.85;H['D01_D02 • gaze_right'].value=.52
 else:
  new.value=0;E['Warm reassurance expression'].value=.75;E['Worried quiet expression'].value=.20;H['D01_D02 • sad'].value=.55
 # Keep eyes visible in this sample; select purposeful front three-quarter angle without slicing topknot.
 if mode=='wide':target=Vector((-.088,-.295,1.06));dr=Vector((-.95,-1.92,.34));lens=36
 elif mode=='elder':target=Vector((-.11,-.38,1.28));dr=Vector((-.83,-.68,.10));lens=48
 else:target=Vector((-.31,-.177,1.25));dr=Vector((.63,-1.43,.06));lens=49
 cam.location=target+dr;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=lens;bpy.context.view_layer.update()
 after=evaluated(); outside=np.where((weights[:,0]+weights[:,1])<1e-5)[0]; outside_drift=float(np.max(np.linalg.norm(after[outside]-before[outside],axis=1))*1000); print('HEAD-NECK GAP', (er.pose.bones['head'].head-er.pose.bones['neck'].tail).length, 'previous translation',approved_head_translation, 'neutral strain',strain(neutral),flush=True)
 print('NECK_QA',f,strain(before),strain(after),'outside drift mm',outside_drift,flush=True)
 s.render.filepath=str(out/f'{f:04d}_{mode}_{talk}.png');bpy.ops.render.render(write_still=True)
 if f==50: bpy.ops.wm.save_as_mainfile(filepath=str(P/'Connected_Head_Static_Benchmark.blend'))
 rows.append(dict(frame=f,mode=mode,elder=ela,hero=hla,neck_selected_vertices=len(ix),neck_bone_length_mm=length*1000,neck_strain_before=strain(before),neck_strain_after=strain(after),neutral_strain=strain(neutral),joint_gap_mm=(er.pose.bones['head'].head-er.pose.bones['neck'].tail).length*1000,previous_translation_mm=np.linalg.norm(approved_head_translation)*1000,outside_neck_drift_mm=outside_drift,actual_elder_forward=tuple(elder_forward()),actual_hero_forward=tuple((transform(hr,'Head').to_3x3()@Vector(hforward)).normalized())))
 print('STILL',f,rows[-1],flush=True)
(P/'connected_head_audit.json').write_text(json.dumps(rows,indent=2));
