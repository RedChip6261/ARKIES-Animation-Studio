import hashlib
import os
import bpy,numpy as np,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Vector
P=Path(os.environ['ARKIES_AMMAMMA_STUDIO']).resolve();m=json.load(open(P/'work/parts.json'))['sections'];d=np.load(P/'work/actor.npz')
src=d['xyz'];T=np.load('quad_trial/render_packet.npz')['tri'];sc=bpy.context.scene
def co(o):
 p=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',p.ravel());return p
def section(i):
 n,a,b,*_=m[i];return T[((T[:,:3]>=a)&(T[:,:3]<a+b)).all(1),:3]
def top(t):
 ids,iv=np.unique(t.ravel(),return_inverse=True);tri=iv.reshape(-1,3).tolist()
 return lambda q: BVHTree.FromPolygons(q[ids].tolist(),tri,all_triangles=True)
def sample(f):
 sc.frame_set(f);g=bpy.context.evaluated_depsgraph_get();q=np.empty_like(src)
 for name,a,n,*_ in m:
  o=bpy.data.objects[name].evaluated_get(g);o.data.vertices.foreach_get('co',q[a:a+n].ravel())
 return q
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=="3e82c3257772ad295adbf3801cf58b55afa4755cb4e74e1ae587bb747f329fbf", "Use exact saved V2 file"
frames=[2,51,85,136,166,228,275,282,307,309,348]
before={f:sample(f)for f in frames}
pallu=bpy.data.objects[m[2][0]];decor=bpy.data.objects[m[3][0]]
p=co(pallu);q=co(decor);r,c=np.mgrid[:301,:101]
def g(r0,c0,rw,cw):return np.exp(-((r-r0)/rw)**2-((c-c0)/cw)**2)
a=g(189,39,14,15);b=g(93,71,9,13)
shoulder=np.zeros_like(p);shoulder[:,2]=.022*a.ravel();shoulder[:,1]=.009*a.ravel()
chest=np.zeros_like(p);chest[:,1]=-.006*b.ravel();chest[:,0]=-.002*b.ravel()
# localized rest-space corrective keys copied to brocade appliques. Basis unchanged.
kdt=KDTree(len(p))
for i,v in enumerate(p):kdt.insert(Vector(v),i)
kdt.balance()
def transfer(delta):
 out=np.empty_like(q)
 for i,v in enumerate(q):
  near=kdt.find_n(Vector(v),6);ids=np.array([s[1]for s in near]);ww=1/(np.array([s[2]for s in near])**2+1.e-8);out[i]=(delta[ids]*ww[:,None]).sum(0)/ww.sum()
 return out
keys=[]
for o,rest,s,corr2 in [(pallu,p,shoulder,chest),(decor,q,transfer(shoulder),transfer(chest))]:
 base=o.shape_key_add(name='Basis',from_mix=False)
 vals=[]
 for name,delta in [('Shoulder clearance',s),('Chest clearance',corr2)]:
  k=o.shape_key_add(name=name,from_mix=False);k.data.foreach_set('co',(rest+delta).ravel());k.value=1.;vals.append(k)
 keys.append(vals)
# Distinct from neutral form: pose-gated keys. Broad early shoulder / late gesture ranges.
for a,b in keys:
 for k,curve in [(a,[(1,1),(20,1),(44,0),(348,0)]),(b,[(1,0),(245,0),(265,1),(348,1)])]:
  for f,v in curve:k.value=v;k.keyframe_insert('value',frame=f)
 for fc in a.id_data.animation_data.action.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='BEZIER';pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
# Exact underlying surfaces, broad comparisons. Distinct underlying triangle bins retained.
x,y,z=src.T
def mask(t,bo):return t[bo[t].all(1)]
P2,S2=section(2),section(4)
ts={'pallu':P2,'skirt':S2,'body':section(0),'blouse':section(1),'rearP':mask(P2,(y>.09)&(z<1.27)),'rearS':mask(S2,y>.06),'frontP':mask(P2,(y<.09)&(z<1.30))}
fmap={k:top(t)for k,t in ts.items()}
pairs=[('pallu','skirt'),('pallu','body'),('pallu','blouse'),('skirt','body'),('skirt','blouse'),('rearP','rearS'),('rearP','body'),('rearP','blouse'),('rearS','body'),('rearS','blouse'),('frontP','body'),('frontP','blouse')]
def check(q):
 trees={k:fn(q)for k,fn in fmap.items()};return [len(trees[a].overlap(trees[b]))for a,b in pairs]
def self_count(t,q):
 tree=top(t)(q);num=0
 for i,j in tree.overlap(tree):
  if i>=j or (t[i,None,:]==t[j,:,None]).any():continue
  num+=1
 return num
out=Path('contact_recovery/eval');out.mkdir(exist_ok=True)
qa=[]
for f,bf in before.items():
 q=sample(f);q.tofile(out/f'{f:04}.bin')
 row={'frame':f,'baseline':check(bf),'candidate':check(q),'pallu_self':self_count(P2,q),'skirt_self':self_count(S2,q)}
 qa.append(row);print(row,flush=True)
Path('contact_recovery/qa.json').write_text(json.dumps({'pairs':pairs,'results':qa,'method':'native sampled evaluated triangles; local pose-gated corrective keys, no source skin/rig edits; appliques have corresponding key displacement'},indent=2))
sc.frame_set(136);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('contact_recovery/Ammamma_Quad_Drape_V3.blend').resolve()),compress=True)
