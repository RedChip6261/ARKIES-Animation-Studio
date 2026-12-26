"""Native actor hand/contact diagnostic using staged approved source.
Only Ammamma armature transforms are authored. Krishna is a frozen actual
source pose and knot, no synthetic replacement. All contact calculations
use evaluated triangles; intended thread contact is not excluded.
"""
from pathlib import Path
import bpy,math,json,sys,numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'test'
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
rig=next(o for o in scene.objects if o.type=='ARMATURE')
body=next(o for o in scene.objects if o.name.startswith('Lakshmi unique'))
hero=next(o for o in scene.objects if o.name.endswith('animated geometry'))
B=rig.data.bones
base={p.name:p.matrix.copy() for p in rig.pose.bones}
basis={p.name:p.matrix_basis.copy() for p in rig.pose.bones}
rig.animation_data_clear()
for p in rig.pose.bones:p.matrix_basis=basis[p.name]
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def wp(name):return base[name].translation.copy()
def normalized_matrix(m):return m.to_quaternion().to_matrix()
def V(x):return Vector(x)
def getmesh(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles()
 vs=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',vs)
 mat=np.array(e.matrix_world,dtype=np.float64);v=vs.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
 fs=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',fs);f=fs.reshape(-1,3)
 e.to_mesh_clear();return v,f
def make(v,f):
 ids,inv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ids].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
kv,kf=getmesh(hero);bv0,bf=getmesh(body)
p=json.load(open('cache/props.json'))[0];knot=V((p['knot'][0]*.003,-p['knot'][2]*.003,p['knot'][1]*.003));knotarr=np.array(knot)
rgb=np.fromfile('cache/tint.f32','<f4').reshape(-1,3)[:len(kv)]
dark=(np.max(rgb,axis=1)<.017)&(np.linalg.norm(kv-knotarr,axis=1)<.046);tf=kf[np.all(dark[kf],axis=1)]
# Full target character BVH for final contact verification, not just local proxy.
kb=make(kv,kf);tb=make(kv,tf)
names={g.index:g.name for g in body.vertex_groups}
def ids_for(*tags,threshold=.3):
 return {v.index for v in body.data.vertices if any(names[g.group].startswith(tags) and g.weight>threshold for g in v.groups)}
def faces_for(ids):return bf[np.any(np.isin(bf,list(ids)),axis=1)]
fingerids={(sd,fi):ids_for(f'{sd}-finger-{fi}-',threshold=.45)for sd in 'lr' for fi in range(1,6)}
handids={sd:ids_for(sd+'-hand',sd+'-finger-',sd+'-forearm',threshold=.3) for sd in 'lr'}
handfaces={sd:faces_for(ids)for sd,ids in handids.items()}
narrowids={sd:ids_for(sd+"-hand",sd+"-finger-",threshold=.13)for sd in "lr"}
narrowfaces={sd:faces_for(ids_for(sd+'-hand',sd+'-finger-',threshold=.13)) for sd in 'lr'}
tips={}
for sd in 'lr':
 tips[sd]=[]
 for fi in range(1,6):
  n=f'{sd}-finger-{fi}-3';h=np.array(wp(n));t=np.array(base[n]@V((0,B[n].length,0)))
  d=ids_for(n,threshold=.35);v=np.array([i for i in d if np.dot(bv0[i]-h,(t-h)/np.linalg.norm(t-h))>.009])
  if not len(v):v=np.array(list(d))
  tips[sd].append(v)
candidates=json.load(open('hand_candidates.json'))
targets={}
for sd in 'lr':
 d=candidates[sd];rec=d['top'][0];Q=Euler(tuple(rec['theta']),'XYZ').to_quaternion();center=V(d['center']);dest=V(d['target'])+V(rec['shift']);T=Matrix.Translation(dest)@Q.to_matrix().to_4x4()@Matrix.Translation(-center)
 targets[sd]=(T,Q)
def aim(name,start,end):
 # Align with a fixed-length anatomical link while preserving baseline
 # twist, rather than translating disjoint elbow/wrist pieces.
 ref=base[name];q=ref.to_quaternion()
 axis=q@V((0,1,0));direction=end-start
 rot=axis.rotation_difference(direction.normalized())@q
 m=rot.to_matrix().to_4x4();m.translation=start
 m[0][1]*=direction.length/B[name].length;m[1][1]*=direction.length/B[name].length;m[2][1]*=direction.length/B[name].length
 return m
def solve_elbow(sd,W,hand_y,blend=.65):
 S=wp(sd+'-upper_arm');E0=wp(sd+'-forearm');W0=wp(sd+'-hand')
 a=(E0-S).length;b=(W0-E0).length
 D=W-S;dc=D.length
 if dc>a+b-.001 or dc<abs(a-b)+.001:
  raise ValueError(f'{sd}: target beyond fixed baseline link reach: {dc:.4f}')
 n=D.normalized();along=(a*a-b*b+dc*dc)/(2*dc);rad=math.sqrt(max(0,a*a-along*along));C=S+n*along
 pole0=E0-C;pole0-=n*pole0.dot(n);desired=W-hand_y.normalized()*b-C;desired-=n*desired.dot(n)
 pole=pole0.normalized().lerp(desired.normalized(),blend).normalized()
 return S,C+pole*rad
def transformed(sd,Q,shift,opened,thumb_adjust=Quaternion(),pole=.65,index_adjust=Quaternion()):
 T0=targets[sd][0];H0=T0@base[sd+'-hand']
 # Back-away translation is world-space; pose remains native finger hierarchy.
 # Q is an extra wrist orientation applied about the closed-pose wrist.
 pivot=H0.translation.copy();T=Matrix.Translation(pivot+shift)@Q.to_matrix().to_4x4()@Matrix.Translation(-pivot)@T0
 hm=T@base[sd+'-hand'];W=hm.translation;hy=hm.to_quaternion()@V((0,1,0))
 S,E=solve_elbow(sd,W,hy,pole)
 result={sd+'-upper_arm':aim(sd+'-upper_arm',S,E),sd+'-forearm':aim(sd+'-forearm',E,W),sd+'-hand':hm}
 for fi in range(1,6):
  for j in range(1,4):
   n=f'{sd}-finger-{fi}-{j}';pn=B[n].parent.name
   # Relative native parent transforms. Blend the actual authored curl
   # toward the anatomically neutral CC0 phalanx orientation during release.
   pbase=base[pn];cb=base[n]
   rel=pbase.inverted()@cb
   neutral=B[pn].matrix_local.inverted()@B[n].matrix_local
   angle_rel=rel.to_quaternion().slerp(neutral.to_quaternion(),opened)
   L=angle_rel.to_matrix().to_4x4();L.translation=rel.translation
   m=result[pn]@L
   if sd=='l' and fi in (1,2) and j==3:
    # Actual thumb distal joint refinement around the joint's head, not
    # translation or scaling of a fingertip.
    head=m.translation.copy();R=Quaternion().slerp(thumb_adjust if fi==1 else index_adjust,1-opened)
    m=Matrix.Translation(head)@R.to_matrix().to_4x4()@Matrix.Translation(-head)@m
   result[n]=m
 return result
def set_native(M):
 # Author absolute pose with native armature/bones and convert to local
 # values, explicitly respecting parent nonuniform scale (inherit NONE).
 m={**base,**M}
 for pb in rig.pose.bones:
  n=pb.name;b=pb.bone
  if n not in M:
   pb.matrix_basis=basis[n];continue
  parent=b.parent;kwargs={} if parent is None else {'parent_matrix':m[parent.name],'parent_matrix_local':parent.matrix_local}
  pb.rotation_mode='QUATERNION';pb.matrix_basis=b.convert_local_to_pose(m[n],b.matrix_local,invert=True,**kwargs)
 bpy.context.view_layer.update()
def audit(label=None):
 bv,bff=getmesh(body)
 assert len(bv)==len(bv0)
 hf={sd:bff[np.any(np.isin(bff,list(handids[sd])),axis=1)] for sd in "lr"}
 nf={sd:bff[np.any(np.isin(bff,list(narrowids[sd])),axis=1)] for sd in "lr"}
 result={}
 for sd in 'lr':
  hb=make(bv,hf[sd]);hb2=make(bv,nf[sd]);pairs=hb.overlap(kb)
  # actual nearest tip pad on dark thread, support pad to full target mesh
  d=[];points=[]
  bvh=tb if sd=='l' else kb
  for ids in tips[sd]:
   vals=[(q[3],i,q[0])for i,v in zip(ids,bv[ids]) for q in [bvh.find_nearest(v.tolist())]]
   x=min(vals,key=lambda a:a[0]);d.append(x[0]);points.append((list(bv[x[1]]),list(x[2])))
  # Triangle overlaps between the two actual actor hands, not excluded.
  result[sd]={'krishna_triangle_pairs':len(pairs),'hand_only_pairs':len(hb2.overlap(kb)),'tip_dist_m':d,'tip_closest_world':points}
  result[sd]['wrist_angle_deg']=math.degrees((rig.pose.bones[sd+'-forearm'].tail-rig.pose.bones[sd+'-forearm'].head).angle(rig.pose.bones[sd+'-hand'].tail-rig.pose.bones[sd+'-hand'].head))
 h1=make(bv,hf['l']);h2=make(bv,hf['r']);result['elder_hand_hand_pairs']=len(h1.overlap(h2))
 # Disjoint distal digit surfaces; topologically adjacent triangles excluded.
 result['digit_pairs']={}
 for sd in 'lr':
  fs=[bff[np.all(np.isin(bff,list(fingerids[(sd,fi)])),axis=1)] for fi in range(1,6)]
  bs=[make(bv,f)for f in fs]
  for i in range(5):
   for j in range(i+1,5):
    count=sum(not bool(set(fs[i][a])&set(fs[j][b])) for a,b in bs[i].overlap(bs[j]))
    if count:result['digit_pairs'][sd+str(i+1)+'/'+str(j+1)]=count
 if label:print(label,json.dumps(result),flush=True)
 return result
active_index=Quaternion()
def build_pose(lo=V((0,0,0)),ro=V((0,0,-.0012)),open_l=0.,open_r=0.,q_l=Quaternion(),q_r=Quaternion(),thumb=Quaternion(),pole=.65):
 return {**transformed('l',q_l,lo,open_l,thumb,pole,active_index),**transformed('r',q_r,ro,open_r,pole=pole)}

if mode=='test':
 initial=audit('INITIAL')
 # Native contact actual pose. Slight underhand retreat for support.
 lo=V((0,0,0));ro=V((0,0,-.0012));thumb=Quaternion()
 set_native(build_pose(lo,ro,thumb=thumb));a=audit('NATIVE_INITIAL')
 # Iterative thumb pad target correction: rotate native distal thumb joint
 # toward the nearest real thread surface by at most 15 degrees.
 for i in range(4):
  d=a['l']['tip_dist_m'][0];pt,target=map(V,a['l']['tip_closest_world'][0])
  h=rig.pose.bones['l-finger-1-3'].head
  q1=(pt-h).normalized().rotation_difference((target-h).normalized())
  move=min(1.,math.radians(15)/max(.001,q1.angle),.85)
  thumb=Quaternion().slerp(q1,move)@thumb
  set_native(build_pose(lo,ro,thumb=thumb));a=audit('THUMB'+str(i))
 # Attempt small contact shifts, exact full overlap validation.
 best=(1e8,None)
 for lx in [0,-.001,.001]:
  for lz in [0,.001,.002,-.001]:
   for rz in [-.0012,-.002,-.003,-.004]:
    L=V((lx,0,lz));R=V((0,0,rz))
    set_native(build_pose(L,R,thumb=thumb));aa=audit()
    sc=10*(aa['l']['krishna_triangle_pairs']+aa['r']['krishna_triangle_pairs']+aa['elder_hand_hand_pairs'])+1000*sum(aa['l']['tip_dist_m'][:2])+500*min(aa['r']['tip_dist_m'])
    if sc<best[0]:best=(sc,(L,R,aa));print('best',sc,list(L),list(R),aa['l']['tip_dist_m'][:2],aa['r']['tip_dist_m'][:3],aa['l']['krishna_triangle_pairs'],aa['r']['krishna_triangle_pairs'],aa['elder_hand_hand_pairs'],flush=True)
 L,R,aa=best[1];set_native(build_pose(L,R,thumb=thumb));audit('FINAL')
 Path('native_parameters.json').write_text(json.dumps({'lo':list(L),'ro':list(R),'thumb':list(thumb),'index':list(active_index),'qa':aa},indent=2))
 scene.render.resolution_x=270;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.cycles.samples=12;scene.cycles.use_denoising=False
 cam=scene.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
 # two useful views, no visibility or geometry changes.
 for n,pos in [('native_contact_detail',knot+V((.35,-.8,.40))),('native_contact_opposite',knot+V((-.55,-.55,.3))),('native_contact_medium',knot+V((.7,-1.5,.4)))]:
  cam.location=pos;cam.rotation_quaternion=(knot-cam.location).to_track_quat('-Z','Y');cam.data.lens=40 if n.endswith('medium') else 60
  scene.render.filepath=str(Path.cwd()/(n+'.png'));bpy.ops.render.render(write_still=True)

if mode in ('candidate','opposition'):
 records=json.load(open('opposition_candidates.json' if mode=='opposition' else 'thumb_candidates.json'));base_target=targets['l']
 def choose_target(rec):
  Q=Euler(tuple(rec['theta']),'XYZ').to_quaternion();center=V(candidates['l']['center']);dest=V(candidates['l']['target'])+V(rec['shift']);targets['l']=(Matrix.Translation(dest)@Q.to_matrix().to_4x4()@Matrix.Translation(-center),Q)
 best=(1e9,None)
 # Each candidate evaluated on actual current armature, not the earlier
 # approximate palm proxy. Include no-thumb baseline as fallback.
 for rec_i,rec in enumerate(records[:6]+[candidates['l']['top'][0]]):
  choose_target(rec)
  q0=Euler(tuple(rec.get('thumb_euler',(0,0,0))),'XYZ').to_quaternion()
  for frac in [1,.90,.78,.60,.35,0.]:
   if rec_i==6 and frac!=0:continue
   thumb=Quaternion().slerp(q0,frac)
   active_index=Quaternion().slerp(Euler(tuple(rec.get('index_euler',(0,0,0))),'XYZ').to_quaternion(),frac)
   for lo in [V((0,0,0)),V((0,-.0008,.001)),V((0,-.0015,.0015))]:
    ro=V((0,0,-.0012))
    set_native(build_pose(lo,ro,thumb=thumb));aa=audit()
    n=aa['l']['krishna_triangle_pairs']+aa['r']['krishna_triangle_pairs']+aa['elder_hand_hand_pairs']+sum(aa['digit_pairs'].values())
    sc=1000*n+1000*sum(aa['l']['tip_dist_m'][:2])+500*max(aa['l']['tip_dist_m'][:2])+100*min(aa['r']['tip_dist_m'])
    if sc<best[0]:
     best=(sc,(rec,lo,ro,thumb,active_index.copy(),aa))
     print('CANDIDATE',rec_i,frac,sc,n,aa['l']['tip_dist_m'][:2],flush=True)
    if n==0 and max(aa['l']['tip_dist_m'][:2])<.0025: break
   if best[0]<7:break
  if best[0]<4:break
 rec,L,R,thumb,active_index,aa=best[1];choose_target(rec);set_native(build_pose(L,R,thumb=thumb));aa=audit('FINAL_CANDIDATE')
 Path('native_parameters.json').write_text(json.dumps({'candidate':rec,'lo':list(L),'ro':list(R),'thumb':list(thumb),'index':list(active_index),'qa':aa},indent=2))
 scene.render.resolution_x=270;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.cycles.samples=12;scene.cycles.use_denoising=False
 cam=scene.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
 for n,pos in [('candidate_detail',knot+V((.35,-.8,.40))),('candidate_opposite',knot+V((-.55,-.55,.3))),('candidate_medium',knot+V((.7,-1.5,.4)))]:
  cam.location=pos;cam.rotation_quaternion=(knot-cam.location).to_track_quat('-Z','Y');cam.data.lens=40 if n.endswith('medium') else 60
  scene.render.filepath=str(Path.cwd()/(n+'.png'));bpy.ops.render.render(write_still=True)

if mode in ('preflight','preflight2','motion','verify-motion','digitqa'):
 params=json.load(open('native_parameters_direct.json'));rec=params['candidate'];Q=Euler(tuple(rec['theta']),'XYZ').to_quaternion();center=V(candidates['l']['center']);dest=V(candidates['l']['target'])+V(rec['shift']);targets['l']=(Matrix.Translation(dest)@Q.to_matrix().to_4x4()@Matrix.Translation(-center),Q)
 L=V(params['lo']);R=V(params['ro']);thumb=Quaternion(params['thumb']);active_index=Quaternion(params.get('index',(1,0,0,0)))
 def timeline(f):
  t=(f-1)/24
  # Support palm approaches first, active pinch second. Retreat before
  # opening. Native easing + individual thumb and phalange trajectories.
  r_on=smooth((t-.08)/1.16);r_off=smooth((t-4.05)/.90);rp=r_on*(1-r_off)
  l_on=smooth((t-.50)/1.45);l_off=smooth((t-3.30)/1.15);lp=l_on*(1-l_off)
  l_close=smooth((t-.54)/.53)*(1-smooth((t-4.03)/.31))
  r_close=smooth((t-.10)/.35)*(1-smooth((t-4.48)/.40))
  lrest=V((.033,-.115,.064));rrest=V((.04,.020,-.065))
  lo=L+lrest*(1-lp);ro=R+rrest*(1-rp)
  ql=Quaternion();qr=Quaternion()
  # Gentle elbow pole follows her own wrist; no hand teleporting.
  return build_pose(lo,ro,.55*(1-l_close),.48*(1-r_close),ql,qr,thumb)
 if mode=='digitqa':
  for f in (1,24,48,64,96,120):
   set_native(timeline(f));a=audit();print('DIGITS',f,a['digit_pairs'],flush=True)
  sys.exit(0)
 rows=[]
 sample_frames=[1,8,16,24,30,36,42,48,56,64,72,80,90,96,104,112,120]
 if mode in ('preflight','preflight2'):
  for f in sample_frames:
   try:
    set_native(timeline(f));a=audit()
    rows.append({'frame':f,'audit':a})
    print('FRAME',f,a['l']['krishna_triangle_pairs'],a['r']['krishna_triangle_pairs'],a['elder_hand_hand_pairs'],a['l']['tip_dist_m'][:2],flush=True)
   except ValueError as ex:print('FRAME FAIL',f,str(ex),flush=True)
  Path('preflight.json').write_text(json.dumps(rows,indent=2))
  if any(r['audit']['l']['krishna_triangle_pairs']+r['audit']['r']['krishna_triangle_pairs']+r['audit']['elder_hand_hand_pairs']+sum(r['audit']['digit_pairs'].values()) for r in rows):raise RuntimeError('Reject sampled preflight with collisions before preview rendering')
  # Three distinct actual poses inspected before committing render time.
  scene.render.resolution_x=270;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.cycles.samples=8;scene.cycles.use_denoising=False
  cam=scene.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
  pos=knot+V((-.65,-.72,.35));cam.location=pos;target=knot+V((.04,.0,.045));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=47
  for f in (1,32,65,103,120):
   set_native(timeline(f));scene.render.filepath=str(Path.cwd()/f'preflight_{f:03}.png');bpy.ops.render.render(write_still=True)
 else:
  # Freeze the exact evaluated one-frame Krishna source pose to a native
  # mesh. This is explicitly a scoped diagnostic, not a claim of native
  # Krishna motion. No new model, no duplicate frame insertion.
  ev=hero.evaluated_get(bpy.context.evaluated_depsgraph_get())
  hm=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
  hero.modifiers.clear();hero.data=hm;hero.animation_data_clear();bpy.context.view_layer.update()
  new_v,new_f=getmesh(hero);assert np.array_equal(new_v,kv) and np.array_equal(new_f,kf)
  scene.render.fps=24;scene.frame_start=1;scene.frame_end=120
  # Store actual armature animation (matrix_basis → location/quaternion/scale)
  # as a native action. Every frame is authored and evaluated; no external cache.
  saved_mods=[(m,m.show_viewport)for ob in scene.objects if ob not in (hero,body,rig) for m in ob.modifiers]
  for m,_ in saved_mods:m.show_viewport=False
  bpy.context.view_layer.update()
  previous={}
  for f in range(1,121):
   scene.frame_set(f);M=timeline(f);set_native(M)
   for n in M:
    pb=rig.pose.bones[n];q=pb.rotation_quaternion.copy()
    if n in previous and previous[n].dot(q)<0:q.negate();pb.rotation_quaternion=q
    previous[n]=q.copy();pb.keyframe_insert('location',frame=f);pb.keyframe_insert('rotation_quaternion',frame=f);pb.keyframe_insert('scale',frame=f)
   a=audit();rows.append({'frame':f,'audit':a})
   print('FRAME',f,a['l']['krishna_triangle_pairs'],a['r']['krishna_triangle_pairs'],a['elder_hand_hand_pairs'],a['l']['tip_dist_m'][:2],flush=True)
  Path('native_motion_qa.json').write_text(json.dumps({'fps':24,'frames':120,'scope':'Actual full Krishna triangles, both Ammamma hands+forearm subsets, inter-elder hand/forearm, actual dark thread pad clearance. Krishna exact static mesh; native elder armature; no voice.', 'rows':rows},indent=2))
  for m,v in saved_mods:m.show_viewport=v
  bpy.context.view_layer.update()
  # Keep a fixed camera on the two actual hands and studio setting.
  scene.render.resolution_x=270;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.cycles.samples=3;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
  cam=scene.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
  cam.location=knot+V((-.65,-.72,.35));target=knot+V((.04,.0,.045));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=47
  scene.frame_set(1);bpy.context.view_layer.update()
  scene.render.image_settings.file_format='PNG'
  out=Path('motion_frames').resolve();out.mkdir(exist_ok=True);scene.render.filepath=str(out/'frame_')
  bpy.ops.wm.save_as_mainfile(filepath=str(Path('native_contact_action.blend').resolve()),compress=True)
  if mode=='motion':
   bad=sum(bool(r['audit']['l']['krishna_triangle_pairs']+r['audit']['r']['krishna_triangle_pairs']+r['audit']['elder_hand_hand_pairs']+sum(r['audit']['digit_pairs'].values())) for r in rows)
   if bad:raise RuntimeError(f'Contact motion rejected: {bad}/120 frames overlap actual mesh; render gated')
   bpy.ops.render.render(animation=True)

if mode=='direct':
 import time
 rng=np.random.default_rng(445)
 # Optimization uses only AMM skin evaluation; unrelated garment geometry
 # nodes are disabled temporarily to avoid rebuilding them each iteration.
 # They are restored before any actual render or final saved action.
 modifiers=[(m,m.show_viewport)for ob in scene.objects if ob not in (hero,body,rig) for m in ob.modifiers]
 for m,_ in modifiers:m.show_viewport=False
 bpy.context.view_layer.update()
 records=json.load(open('opposition_candidates.json'));base_target=targets['l']
 xbase=np.r_[records[0]['theta'],records[0]['shift'],records[0]['thumb_euler'],records[0]['index_euler']]
 best=[]
 def evaluate(x,rec=False):
  global active_index
  Q=Euler(tuple(x[:3]),'XYZ').to_quaternion();center=V(candidates['l']['center']);dest=V(candidates['l']['target'])+V(x[3:6]);targets['l']=(Matrix.Translation(dest)@Q.to_matrix().to_4x4()@Matrix.Translation(-center),Q)
  thumb=Euler(tuple(x[6:9]),'XYZ').to_quaternion();active_index=Euler(tuple(x[9:12]),'XYZ').to_quaternion()
  set_native(build_pose(V((0,0,0)),V((0,0,-.0012)),thumb=thumb))
  bv,bff=getmesh(body)
  fs=bff[np.any(np.isin(bff,list(handids['l'])),axis=1)]
  hb=make(bv,fs);n=len(hb.overlap(kb))
  fs1=bff[np.all(np.isin(bff,list(fingerids[('l',1)])),axis=1)]
  fs2=bff[np.all(np.isin(bff,list(fingerids[('l',2)])),axis=1)]
  d=sum(not bool(set(fs1[i])&set(fs2[j])) for i,j in make(bv,fs1).overlap(make(bv,fs2)))
  dd=[min(tb.find_nearest(v.tolist())[3] for v in bv[ids]) for ids in tips['l'][:2]]
  # Penalize all actual intersections; robust margin from the actual yarn
  # surface (small but positive gap is the fabric/pad clearance).
  score=n*4+d*5+1000*sum(dd)+350*max(dd)+max(0,.0005-min(dd))*1200
  return score,{'pairs':n,'digit_pairs':d,'distances':dd,'theta':x[:3].tolist(),'shift':x[3:6].tolist(),'thumb_euler':x[6:9].tolist(),'index_euler':x[9:12].tolist(),'score':score}
 starttime=time.time()
 # Exact optimization, seed 8 proxy candidates and relaxed distal angles.
 for rec in records:
  for frac in (1,.85,.65):
   x=np.r_[rec['theta'],rec['shift'],np.array(rec['thumb_euler'])*frac,np.array(rec['index_euler'])*frac]
   q,row=evaluate(x);best.append((q,x,row));best.sort(key=lambda b:b[0]);best=best[:8]
 print('DIRECT_START',best[0][2],'seconds',time.time()-starttime,flush=True)
 for step,n in ((.10,140),(.04,100),(.015,80),(.006,60)):
  for j in range(n):
   x=best[j%len(best)][1]+np.r_[rng.normal(0,.45*step,3),rng.normal(0,.025*step,3),rng.normal(0,step,3),rng.normal(0,step,3)]
   if max(np.linalg.norm(x[6:9]),np.linalg.norm(x[9:12]))>.9:continue
   q,row=evaluate(x);best.append((q,x,row));best.sort(key=lambda b:b[0]);best=best[:8]
   if best[0][2]['pairs']==0 and best[0][2]['digit_pairs']==0 and max(best[0][2]['distances'])<.002 and min(best[0][2]['distances'])>.00025:break
  print('DIRECT',step,best[0][2],'seconds',time.time()-starttime,flush=True)
  if best[0][2]['pairs']==0 and best[0][2]['digit_pairs']==0 and max(best[0][2]['distances'])<.002 and min(best[0][2]['distances'])>.00025:break
 rec=best[0][2];Q=Euler(tuple(rec['theta']),'XYZ').to_quaternion();center=V(candidates['l']['center']);dest=V(candidates['l']['target'])+V(rec['shift']);targets['l']=(Matrix.Translation(dest)@Q.to_matrix().to_4x4()@Matrix.Translation(-center),Q)
 thumb=Euler(tuple(rec['thumb_euler']),'XYZ').to_quaternion();active_index=Euler(tuple(rec['index_euler']),'XYZ').to_quaternion()
 # Restore all actual source modifier states and re-evaluate.
 for m,prev in modifiers:m.show_viewport=prev
 set_native(build_pose(V((0,0,0)),V((0,0,-.0012)),thumb=thumb));aa=audit('DIRECT_FINAL')
 Path('native_parameters_direct.json').write_text(json.dumps({'candidate':rec,'lo':[0,0,0],'ro':[0,0,-.0012],'thumb':list(thumb),'index':list(active_index),'qa':aa},indent=2))
