"""Blender BVH checks on exported native vertices. Triangles in the selected surface regions only."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np,json,sys,hashlib
a=np.load('work/actor.npz');meta=json.load(open('work/parts.json'))
T=a['tri'][:,:3];p=a['xyz'];W=a['weights0']
def sec(i):
 n,first,len1,base,ntri,b=meta['sections'][i];return T[base:base+ntri]
def choose(t,mask):
 return t[np.all(mask[t],axis=1)]
def topology(t):
 ids,inv=np.unique(t.reshape(-1),return_inverse=True);tri=inv.reshape(-1,3).tolist()
 return lambda q: BVHTree.FromPolygons(q[ids].tolist(),tri,all_triangles=True,epsilon=0)
def limb(s):
 cols=[i for i,n in enumerate(meta['rig']) if n.startswith((s+'-finger',s+'-hand'))]
 return topology(choose(sec(0),W[:,cols].sum(axis=1)>.32))
rh=limb('r');lh=limb('l')
x,y,z=p.T
skirt=topology(choose(sec(4),(y<.085)&(z>.52)))
fall=topology(choose(sec(2),(y<.095)&(z<1.303)))
trim=topology(choose(sec(2),(x>-.15)&(x<.086)&(z>.83)&(z<1.0)&(y<-.056)))
# The free end and the embroidery share a bind. Test the underlying cloth.
back=topology(choose(sec(2),(y>.152)&(z<1.025)))
rear=topology(choose(sec(4),(y>.108)&(z>.57)))
side=topology(choose(sec(4),(x>.069)&(z>.57)))
trunkcols=[i for i,n in enumerate(meta['rig']) if i<W.shape[1] and any(key in n for key in ('thigh','pelvis','spine'))]
hip=topology(choose(sec(0),(x[:W.shape[0]]>.075)&(z[:W.shape[0]]>.623)&(z[:W.shape[0]]<.877)&(W[:,trunkcols].sum(axis=1)>.65)))
rows=[];cache=None
args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
for f in (map(int,args) if args else range(1,349)):
 path=Path(f'work/eval/{f:04d}.bin')
 assert json.loads(path.with_suffix('.json').read_text())['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
 q=np.fromfile(path,'f').reshape(-1,3)
 if cache is None:
  cache=skirt(q);rear_tree=rear(q);side_tree=side(q)
  ii,nn=meta['sections'][4][1:3];static=q[ii:ii+nn].copy()
 assert np.array_equal(static,q[ii:ii+nn])
 cloth=fall(q);br=trim(q);R=rh(q);L=lh(q)
 vals=[len(A.overlap(B))for A,B in [(br,cache),(R,cloth),(L,cloth),(R,cache),(L,cache),(back(q),rear_tree),(hip(q),side_tree)]]
 rows.append([f,*vals])
 if any(vals)or f%50==0:print(f,vals,flush=True)
names=['frame','lower_front_pallu_vs_skirt','right_hand_vs_pallu','left_hand_vs_pallu','right_hand_vs_skirt','left_hand_vs_skirt','back_pallu_vs_skirt','left_hip_vs_skirt']
result={'method':'Blender BVHTree.overlap, triangle pairs in named regions from check_contact.py, excluding embroidery.','columns':names,'per_frame':rows,'tested_frames':len(rows),'max_pairs':np.max(np.array(rows)[:,1:],axis=0).tolist()}
print('max',result['max_pairs'])
Path('work/contact'+('_sample' if args else '')+'.json').write_text(json.dumps(result))
