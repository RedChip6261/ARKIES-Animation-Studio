"""Replace generic eye-region compression with source-indexed real lid,
lash, and sclera target. Brows stay exactly unchanged. Actual body ray
supports avoid exposed white/iris patches in closed pose."""
from pathlib import Path
import json,numpy as np,sys,shutil
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];role=args[0];R=Path(__file__).resolve().parents[1];src=R/'output'/role;name=role+'_blink_anatomical_trial';o=R/'output'/name;o.mkdir(exist_ok=True)
for n in ['geometry.npz','native.json','expression_targets.npz','expression_QA.json']:shutil.copy2(src/n,o/n)
rec=json.load(open(o/'native.json'));g=np.load(o/'geometry.npz');P=g['p'];D=dict(np.load(o/'expression_targets.npz'));delta=np.zeros_like(P);old=D['blink'].copy();parts={s[0]:(s[1],s[2])for s in rec['sections']};k=next(k for k in parts if 'integrated CC0' in k);a,n=parts[k];body=P[a:a+n];fs=[[i-a for i in f]for f in rec['polygons']if min(f)>=a and max(f)<a+n];tree=BVHTree.FromPolygons(body.tolist(),fs,all_triangles=False,epsilon=0);stats={}
def fit(q,offset):
 for i,v in enumerate(q.reshape(-1,3)):
  hit,_,__,d=tree.ray_cast(Vector((float(v[0]),-.7,float(v[2]))),Vector((0,1,0)),1.5)
  if hit is None:raise RuntimeError((name,i,v.tolist(),'native skin not found'))
  v[1]=float(hit.y)+offset
for k,(a,n) in parts.items():
 if not k.startswith('Face • eye, lids, brow'):continue
 assert n==5796;V=P[a:a+n].copy();Q=V.copy();scl=V[:2604].reshape(31,84,3);lo=scl[0,:,2];hi=scl[-1,:,2];t=np.linspace(0,1,84);target=lo*.54+hi*.46-.00035*np.sin(np.pi*t)
 # Hide the actual visible eye insert behind exact organic skin, not only
 # compress the entire rectangular eye region.
 q=Q[:2604].reshape(31,84,3);q[:,:,2]=target[None,:]+(scl[:,:,2]-target[None,:])*.045;fit(q,+.0045)
 # Upper hood remains skin-tinted and covers from unchanged upper fold to
 # closed lid line. Preserve the root upper contour without giant white brows.
 hood=V[2604:3192].reshape(7,84,3);q=Q[2604:3192].reshape(7,84,3);f=np.linspace(0,1,7)[:,None];q[:,:,2]=target[None,:]*(1-f)+hood[-1,:,2][None,:]*f;fit(q,-.00105)
 lash=V[3192:3696].reshape(6,84,3);q=Q[3192:3696].reshape(6,84,3);center=lash[:,:,2].mean(0);q[:,:,2]=target[None,:]+(lash[:,:,2]-center[None,:])*.54;fit(q,-.0020)
 # Actual lower lid rail's thickness retained and integrated below upper lash.
 for s,e,fraction,offset in [(3696,4368,.95,-.00155),(4368,5040,.42,-.00095)]:
  rail=V[s:e].reshape(84,8,3);q=Q[s:e].reshape(84,8,3);cz=rail[:,:,2].mean(1);new=cz+(target-cz)*fraction;q[:,:,2]=new[:,None]+(rail[:,:,2]-cz[:,None])*.67;fit(q,offset)
 # White/silver brows never move down to closed eye; their original 9x84
 # native vertices, colors and support geometry remain unchanged.
 assert np.array_equal(Q[5040:],V[5040:]);delta[a:a+n]=Q-V
 stats[k]={'original_brow_max_delta_m':float(np.max(np.linalg.norm(old[a+5040:a+n],axis=1))),'corrected_brow_max_delta_m':0.,'corrected_sclera_behind_actual_skin_m':.0045,'maximum_actual_target_delta_m':float(np.max(np.linalg.norm(Q-V,axis=1)))}
D['blink']=delta;np.savez_compressed(o/'expression_targets.npz',**D);r=json.load(open(o/'expression_QA.json'));r['role']=name;r['targets']['blink']={'changed_vertices':int(np.count_nonzero(np.linalg.norm(delta,axis=1)>1e-6)),'max_deformation_m':float(np.max(np.linalg.norm(delta,axis=1)))};json.dump(r,open(o/'expression_QA.json','w'),indent=2);rec['role']=name;json.dump(rec,open(o/'native.json','w'),indent=1);rep={'role':name,'base_geometry_sha':rec['geometrySHA'],'eyes':stats,'all_other_expression_targets_byte_identical':all(np.array_equal(D[k],np.load(src/'expression_targets.npz')[k])for k in D if k!='blink'),'scope':'actual source indexed lids, hidden sclera and fixed eyebrow, static closed target only'};json.dump(rep,open(o/'blink_anatomical_QA.json','w'),indent=2);print(rep,flush=True)
