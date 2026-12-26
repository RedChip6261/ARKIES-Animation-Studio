import bpy,sys,json,math,pathlib,numpy as np
from mathutils import Vector, Matrix, Quaternion,Euler
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene; scene.frame_set(1); bpy.context.view_layer.update()
rig=next(o for o in scene.objects if o.type=='ARMATURE');body=next(o for o in scene.objects if o.name.startswith('Lakshmi unique'));hero=next(o for o in scene.objects if o.name.endswith('animated geometry'))
def worldmesh(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles()
 v=np.array([ev.matrix_world@p.co for p in m.vertices],dtype=np.float64);f=np.array([tuple(t.vertices) for t in m.loop_triangles],dtype=np.int32)
 ev.to_mesh_clear();return v,f
kv,kf=worldmesh(hero);bv,bf=worldmesh(body)
p=json.load(open('cache/props.json'))[0];knot=np.array((p['knot'][0]*.003,-p['knot'][2]*.003,p['knot'][1]*.003));rgb=np.fromfile('cache/tint.f32','<f4').reshape(-1,3)[:len(kv)]
dark=(np.max(rgb,axis=1)<.017)&(np.linalg.norm(kv-knot,axis=1)<.046);tf=kf[np.all(dark[kf],axis=1)]; kregion=kf[np.any(np.linalg.norm(kv[kf]-knot,axis=2)<.20,axis=1)]
def make(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
kb=make(kv,kregion);tb=make(kv,tf)
names={g.index:g.name for g in body.vertex_groups}
def ids_for(*tags,threshold=.3):return {v.index for v in body.data.vertices if any(names[g.group].startswith(tags) and g.weight>threshold for g in v.groups)}
def bone_xyz(n,tail=False):b=rig.pose.bones[n];return np.array(rig.matrix_world@(b.tail if tail else b.head))
side='l';hand=ids_for('l-hand','l-finger-',threshold=.13);hf=bf[np.any(np.isin(bf,list(hand)),axis=1)]
hi=np.union1d(np.array(list(hand)),np.unique(hf));remap={i:j for j,i in enumerate(hi)};hf=np.array([[remap[i]for i in r]for r in hf]);hv=bv[hi].copy()
tips=[]
for fi in (1,2):
 d=ids_for(f'l-finger-{fi}-3',threshold=.35);h=bone_xyz(f'l-finger-{fi}-3');t=bone_xyz(f'l-finger-{fi}-3',True)
 d=np.array([i for i in d if i in remap and np.dot(bv[i]-h,(t-h)/np.linalg.norm(t-h))>.009])
 tips.append(np.array([remap[i] for i in d]))
thweights=np.zeros(len(hi))
for j,i in enumerate(hi):
 thweights[j]=sum(g.weight for g in body.data.vertices[int(i)].groups if names[g.group]=='l-finger-1-3')
thjoint=bone_xyz('l-finger-1-3')
data=json.load(open('hand_candidates.json'))['l'];center=np.array(data['center']);target=np.array(data['target']);old=data['top'][0]
def rotate(theta):return np.array(Euler(tuple(theta),'XYZ').to_matrix())
def measure(x):
 R=rotate(x[:3]);new=(hv-center)@R.T+target+x[3:6];j=(thjoint-center)@R.T+target+x[3:6]
 tR=rotate(x[6:]);new += ((new-j)@tR.T+j-new)*thweights[:,None]
 ov=len(make(new,hf).overlap(kb))
 dd=[min(tb.find_nearest(v.tolist())[3]for v in new[idx])for idx in tips]
 score=ov*3+sum(dd)*1000+max(dd)*500+abs(dd[0]-dd[1])*200+max(0,np.linalg.norm(x[6:])-.35)*5
 return score,{'pairs':ov,'distances':dd,'theta':x[:3].tolist(),'shift':x[3:6].tolist(),'thumb_euler':x[6:].tolist(),'score':score}
rng=np.random.default_rng(2029);base=np.r_[old['theta'],old['shift'],[0,0,0]];q,r=measure(base);best=[(q,base,r)]
for step in [0.18,.11,.06,.03,.012,.005]:
 for i in range(250):
  x=best[i%len(best)][1]+np.r_[rng.normal(0,step*.6,3),rng.normal(0,step*.018,3),rng.normal(0,step,3)]
  if np.linalg.norm(x[6:])>.65:continue
  q,r=measure(x);best.append((q,x,r));best.sort(key=lambda v:v[0]);best=best[:6]
 print(step,best[0][2],flush=True)
Path=pathlib.Path
Path('thumb_candidates.json').write_text(json.dumps([b[2] for b in best],indent=2))
