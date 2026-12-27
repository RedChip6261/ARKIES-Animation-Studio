"""Coherent local face proportion correction for unapproved farmer proposal;
reduce visibly ballooned lower jaw without reusing another character's face."""
from pathlib import Path
import json,numpy as np,hashlib,sys
R=Path(__file__).resolve().parents[1];src=R/'output/family_b_groom_trial';o=R/'output/family_b_head_trial';o.mkdir(exist_ok=True);g=np.load(src/'geometry.npz');P=g['p'].copy();C=g['c'];T=g['tri'];rec=json.load(open(src/'native.json'));orig=P.copy();z0=rec['neck_plane'];h=rec['design']['height']-z0;t=(P[:,2]-z0)/h
# Every native head component receives the same smooth actual warp; the neck
# base remains untouched, avoiding a pasted/isolated face. Preserve broad
# male skull/shoulders, reduce only exaggerated lower jaw fullness.
mask=np.exp(-((t-.23)/.21)**2)*np.clip(t/.08,0,1);active=np.zeros(len(P),bool)
for name,a,n,*_ in rec['sections']:
 if 'integrated CC0 body' in name or name.startswith('Face •') or name.startswith('Hair •'):active[a:a+n]=True
P[:,0]*=(1-.115*mask*active).astype('f');np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);rec['role']='family_b_head_trial';rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();json.dump(rec,open(o/'native.json','w'),indent=1);rep={'role':'family_b_head_trial','source_role':'family_b','max_change_m':float(np.max(np.linalg.norm(P-orig,axis=1))),'changed_vertices':int((np.linalg.norm(P-orig,axis=1)>1e-8).sum()),'source_topology_unchanged':True,'geometry_sha':rec['geometrySHA']};json.dump(rep,open(o/'head_proportion_QA.json','w'),indent=2);print(rep,flush=True)
