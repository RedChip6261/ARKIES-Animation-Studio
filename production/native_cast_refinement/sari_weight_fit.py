"""Fit a sari's deformations to its own real torso garment and hanging skirt, not skin-tight motion."""
import bpy,sys,pathlib,numpy as np, math,json
from mathutils.kdtree import KDTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(args[0]);o=next(o for o in bpy.context.scene.objects if 'connected native woven' in o.name.lower());upper=next(o for o in bpy.context.scene.objects if 'fitted choli/tunic' in o.name.lower())
assert len(o.data.vertices)==33449
oldnames=[g.name for g in o.vertex_groups]
def sm(a,b,x):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def wg(ob,v):return {ob.vertex_groups[g.group].name:g.weight for g in v.groups}
def add(m,n,w):m[n]=m.get(n,0)+w
def blend(a,b,t):return {k:(1-t)*a.get(k,0)+t*b.get(k,0)for k in a.keys()|b.keys()}
def assign(v,m):
 z=sum(m.values());assert z>0
 for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
 for k,w in m.items():
  if w<.00001:continue
  g=o.vertex_groups.get(k)or o.vertex_groups.new(name=k);g.add([v.index],w/z,'REPLACE')
kd=KDTree(len(upper.data.vertices))
for v in upper.data.vertices:kd.insert(v.co,v.index)
kd.balance();rows=np.array([v.co[:]for v in o.data.vertices]).reshape(-1,3);pal=rows[14688:].reshape(257,73,3);top=int(np.argmax(pal.mean(1)[:,2]))
# Relax hanging skirt dependence on individual thigh movement. The leg space
# remains real; its two sides share gravity rather than sticking to the thigh.
for v in o.data.vertices[:14688]:
 i=v.index//144; x,y,z=v.co;t=i/101;w=wg(o,v);theta=2*math.pi*(v.index%144)/144
 # more thigh response near hem, but always share between both thighs
 pelvis=.45+.46*sm(.50,.99,t);side=.5+.12*math.sin(theta)
 new={'pelvis':pelvis,'l-thigh':(1-pelvis)*side,'r-thigh':(1-pelvis)*(1-side)}
 # Preserve the actual pallu junction and upper skirt support.
 strength=.8*sm(1,.86,t)
 assign(v,blend(w,new,strength))
# Make shoulder and the draped torso follow the underlying choli's actual
# armature weights. The free end below waist remains attached to pelvis.
for v in o.data.vertices[14688:]:
 i=(v.index-14688)//73;t=i/256;w=wg(o,v)
 nearest=kd.find_n(v.co,5);weights=np.array([1/max(d,.004)**2 for _,_,d in nearest]);weights/=weights.sum()
 m={}
 for (_,j,d),weight in zip(nearest,weights):
  for k,g in wg(upper,upper.data.vertices[j]).items():add(m,k,g*weight)
 if not m:continue
 distance=nearest[0][2]
 strength=sm(.065,.019,distance)*sm(.01,.13,t)*sm(.93,.72,t)*.9
 # increase exact shoulder response for top rollover; front lower stays tucked.
 strength=max(strength,sm(24,6,abs(i-top))*.80)
 assign(v,blend(w,m,float(strength)))
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
