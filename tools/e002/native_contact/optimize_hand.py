import bpy,sys,json,math,pathlib,numpy as np, random,time
from mathutils import Vector,Matrix,Quaternion,Euler
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
rig=next(o for o in scene.objects if o.type=='ARMATURE');body=next(o for o in scene.objects if o.name.startswith('Lakshmi unique'));hero=next(o for o in scene.objects if o.name.endswith('animated geometry'))
def worldmesh(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles()
 v=np.array([ev.matrix_world@p.co for p in m.vertices],dtype=np.float64);f=np.array([tuple(t.vertices) for t in m.loop_triangles],dtype=np.int32)
 ev.to_mesh_clear();return v,f
kv,kf=worldmesh(hero);bv,bf=worldmesh(body)
p=json.load(open('cache/props.json'))[0];knot=np.array((p['knot'][0]*.003,-p['knot'][2]*.003,p['knot'][1]*.003));rgb=np.fromfile('cache/tint.f32','<f4').reshape(-1,3)[:len(kv)]
# Thread geometry is actual source dark yarn within 43mm of knot. Narrow region prevents other dark clothing.
dark=(np.max(rgb,axis=1)<.017)&(np.linalg.norm(kv-knot,axis=1)<.046);tf=kf[np.all(dark[kf],axis=1)];print('thread triangles',len(tf),flush=True)
# BVH local region all character geometry incl thread, avoid expensive global rebuild.
kregion=kf[np.any(np.linalg.norm(kv[kf]-knot,axis=2)<.20,axis=1)]
def make(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
kb=make(kv,kregion);tb=make(kv,tf)
names={g.index:g.name for g in body.vertex_groups}
def ids_for(*tags,threshold=.3):
 return {v.index for v in body.data.vertices if any(names[g.group].startswith(tags) and g.weight>threshold for g in v.groups)}
def bone_xyz(n,tail=False):b=rig.pose.bones[n];return np.array(rig.matrix_world@(b.tail if tail else b.head))
rng=np.random.default_rng(311)
random.seed(2)
results={}
for side in ('l','r'):
 hand=ids_for(side+'-hand',side+'-finger-',threshold=.13)
 hf=bf[np.any(np.isin(bf,list(hand)),axis=1)]
 hi=np.union1d(np.array(list(hand)),np.unique(hf)); remap={i:j for j,i in enumerate(hi)}
 hf=np.array([[remap[i]for i in r]for r in hf])
 hv=bv[hi].copy()
 tips=[]
 for fi in (1,2,3,4,5):
  d=ids_for(f'{side}-finger-{fi}-3',threshold=.35)
  h=bone_xyz(f'{side}-finger-{fi}-3');t=bone_xyz(f'{side}-finger-{fi}-3',True)
  # fleshy distal phalanx vertices, include pad rather than vertex far away.
  d=np.array([i for i in d if i in remap and np.dot(bv[i]-h,(t-h)/np.linalg.norm(t-h))>.009])
  if not len(d):d=np.array([i for i in ids_for(f'{side}-finger-{fi}-3',threshold=.3) if i in remap])
  tips.append(np.array([remap[i] for i in d]))
 thumb=hv[tips[0]].mean(0);index=hv[tips[1]].mean(0);pinch=(thumb+index)*.5
 wrist=bone_xyz(side+'-hand');shoulder=bone_xyz(side+'-upper_arm');elbow=bone_xyz(side+'-forearm')
 armY=(bone_xyz(side+'-hand',True)-wrist);armY/=np.linalg.norm(armY)
 baseline=np.concatenate([np.zeros(3),np.zeros(3)])
 if side=='l':
  center=pinch;target=knot+np.array([0.,-.006,.012])
 else:
  center=hv[np.concatenate(tips)].mean(0);target=center+np.array([.01,0,.022])
 print('begin',side,'center',center,'target',target,'wrist',wrist,flush=True)
 # transform by R around center and final center location, theta in rad.
 def rotate(theta):return np.array(Euler(tuple(theta),'XYZ').to_matrix())
 def measure(x,extra=False):
  R=rotate(x[:3]);new=(hv-center)@R.T+target+x[3:]
  W=R@(wrist-center)+target+x[3:];Y=R@armY
  # wrist direction should broadly follow forearm. Use original elbow as estimate.
  # Actual elbow re-solved later; prevent dramatic reverse anatomical orientation.
  fore=W-elbow;fore/=max(1e-9,np.linalg.norm(fore))
  angle=math.acos(np.clip(fore@Y,-1,1));reach=np.linalg.norm(W-shoulder)
  if reach>.47 or angle>2.0:return 10000+1000*reach+angle,{}
  hb=make(new,hf);pairs=hb.overlap(kb);ov=len(pairs)
  if side=='l':
   dd=[]
   for idx in tips[:2]:
    dist=min(tb.find_nearest(v.tolist())[3]for v in new[idx])
    dd.append(dist)
   # Contact with thread, not other hand. Keep both pads within ~5mm;
   # exact triangle overlap is disallowed, not excluded.
   score=ov*1.5 + sum(dd)*1000 + max(dd)*500 + abs(dd[0]-dd[1])*200 + max(0,angle-.9)*20
  else:
   # Support beneath wrist: fingertips near real Krishna forearm or sleeve
   # but not entering. Measure non-thumb pads and proximity to wrist.
   fun=kb
   dd=[min(fun.find_nearest(v.tolist())[3]for v in new[idx])for idx in tips]
   score=ov*1.5+sum(sorted(dd)[:3])*650+min(dd)*700 + max(0,angle-.7)*20
  return score,{'pairs':ov,'distances':dd,'angle_deg':angle*180/math.pi,'wrist':W.tolist(),'theta':x[:3].tolist(),'shift':x[3:].tolist(),'score':score}
 # randomized coarse search, then multi-scale local improvements.
 best=[]
 for j in range(900):
  if j==0:x=np.zeros(6)
  else:
   ang=rng.normal(0,.48 if j<600 else .8,3);off=rng.normal(0,.023 if side=='l' else .018,3)
   x=np.r_[ang,off]
  score,rec=measure(x)
  if rec:
   best.append((score,x,rec));best.sort(key=lambda q:q[0]);best=best[:6]
 for step in [.11,.06,.025,.01,.004]:
  stepT=step*.032
  for i in range(80):
   x=best[i%min(3,len(best))][1]+np.r_[rng.normal(0,step,3),rng.normal(0,stepT,3)]
   q,rec=measure(x)
   if rec:
    best.append((q,x,rec));best.sort(key=lambda q:q[0]);best=best[:6]
  print('stage',side,step,best[0][2],flush=True)
 results[side]={'center':center.tolist(),'target':target.tolist(),'top':[q[2] for q in best]}
 print('result',side,results[side],flush=True)
pathlib.Path('hand_candidates.json').write_text(json.dumps(results,indent=2))
