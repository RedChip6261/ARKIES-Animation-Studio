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
weights={};joints={};digit_faces={}
for fi in (1,2):
 weights[fi]=np.zeros(len(hi))
 for j,i in enumerate(hi):
  weights[fi][j]=sum(g.weight for g in body.data.vertices[int(i)].groups if names[g.group]==f'l-finger-{fi}-3')
 joints[fi]=bone_xyz(f'l-finger-{fi}-3')
 d=ids_for(f'l-finger-{fi}-',threshold=.45);ff=bf[np.all(np.isin(bf,list(d)),axis=1)];digit_faces[fi]=np.array([[remap[n] for n in f] for f in ff if all(n in remap for n in f)])
data=json.load(open('hand_candidates.json'))['l'];center=np.array(data['center']);target=np.array(data['target']);p=json.load(open('native_parameters.json'));old=p['candidate']
def rotate(theta):return np.array(Euler(tuple(theta),'XYZ').to_matrix())
def measure(x):
 R=rotate(x[:3]);new=(hv-center)@R.T+target+x[3:6]
 for fi,sl in [(1,slice(6,9)),(2,slice(9,12))]:
  j=(joints[fi]-center)@R.T+target+x[3:6];tR=rotate(x[sl]);new += ((new-j)@tR.T+j-new)*weights[fi][:,None]
 ov=len(make(new,hf).overlap(kb))
 dp=sum(not bool(set(digit_faces[1][a])&set(digit_faces[2][b])) for a,b in make(new,digit_faces[1]).overlap(make(new,digit_faces[2])))
 dd=[min(tb.find_nearest(v.tolist())[3]for v in new[idx])for idx in tips]
 score=ov*5+dp*5+sum(dd)*1000+max(dd)*300+abs(dd[0]-dd[1])*100+max(0,.0006-min(dd))*600+max(0,np.linalg.norm(x[6:9])-.45)*10+max(0,np.linalg.norm(x[9:])-.45)*10
 return score,{'pairs':ov,'digit_pairs':dp,'distances':dd,'theta':x[:3].tolist(),'shift':x[3:6].tolist(),'thumb_euler':x[6:9].tolist(),'index_euler':x[9:12].tolist(),'score':score}
rng=np.random.default_rng(2049);base=np.r_[old['theta'],np.array(old['shift'])+np.array(p['lo']),list(Quaternion(p['thumb']).to_euler('XYZ')),[0,0,0]]
q,r=measure(base);best=[(q,base,r)];print('initial',r,flush=True)
# Wider coarse opposition search, then local contract. Total candidates
# bounded; all results still require native evaluated surface QA.
for step,n in [(.34,600),(.18,450),(.09,350),(.04,300),(.018,250),(.007,200)]:
 for i in range(n):
  x=best[i%len(best)][1]+np.r_[rng.normal(0,step*.65,3),rng.normal(0,step*.022,3),rng.normal(0,step,3),rng.normal(0,step,3)]
  if np.linalg.norm(x[6:9])>.95 or np.linalg.norm(x[9:])>.95:continue
  q,r=measure(x);best.append((q,x,r));best.sort(key=lambda v:v[0]);best=best[:8]
 print(step,best[0][2],flush=True)
pathlib.Path('opposition_candidates.json').write_text(json.dumps([b[2] for b in best],indent=2))
