"""Bounded independent garment silhouette study. Preserve exact source indices,
native sewing, animation weights and all anatomy. No production promotion here."""
import pathlib,sys,json,hashlib,numpy as np
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parents[1];role=sys.argv[sys.argv.index('--')+1];src=R/'output'/role;o=R/'output'/(role+'_art_drape_trial_v3');o.mkdir(exist_ok=True)
g=np.load(src/'geometry.npz');P=g['p'];C=g['c'];T=g['tri'];rec=json.load(open(src/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']}
key=next(k for k in parts if 'connected native woven' in k or 'continuous axial quad skirt' in k);a,n=parts[key];Q0=P[a:a+n].copy();S0=Q0[:14688].reshape(102,144,3);ff=[[v-a for v in f]for f in F if min(f)>=a and max(f)<a+n];sets=list(map(set,ff))
other={}
for k,(off,nn) in parts.items():
 if k==key or not ('Wardrobe' in k or 'integrated CC0' in k or 'scroll case' in k):continue
 f=[[v-off for v in q]for q in F if min(q)>=off and max(q)<off+nn];other[k]=BVHTree.FromPolygons(P[off:off+nn].tolist(),f,all_triangles=False,epsilon=0)
u=np.linspace(0,1,102)[:,None];th=np.linspace(0,2*np.pi,144,endpoint=False)[None,:]
def ga(v,c,w):return np.exp(-((v-c)/w)**2)
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def trial(scale):
 # Lower wrap follows legs; rear bulk reduced independently from front.
 # Preserve seam and top body support at waist by gradual soft blend.
 sx=1-scale*(.09+.27*ga(u,.24,.34)+.15*ga(u,.68,.19))*(1-sm((u-.68)/.32))-.24*scale*sm((u-.67)/.33)
 sy=1-scale*(.05+.10*ga(u,.29,.30)+.22*ga(u,.75,.19))*(1-sm((u-.68)/.32))-.24*scale*sm((u-.65)/.35)
 if role=='ila':
  sx+=.20*sm((.52-u)/.52)
  sy+=.055*sm((.40-u)/.4)
 S=S0.copy();cy=(S0[:,:,1].max(1)+S0[:,:,1].min(1))/2
 S[:,:,0]*=sx;S[:,:,1]=cy[:,None]+(S[:,:,1]-cy[:,None])*sy
 # Soft, long folds, angled plicatures toward waist; moderate relief
 # provides non-cylindrical drape, existing border remains exact colour.
 ph=np.arctan2(S[:,:,0],cy[:,None]-S[:,:,1])
 env=sm((1-u)/.15)*(.28+.72*np.sin(np.pi*u)**.7)
 relief=scale*env*(.012*(.5+.5*np.cos(5*ph+2.1*u))**4+.006*(.5+.5*np.cos(11*ph-5*u))**5)
 if role=='ila':
  front=sm((np.cos(ph)+.12)/.8)
  # More legible asymmetric front pleats and smooth alternating cloth folds.
  relief+=.009*env*front*(.5+.5*np.cos(19*ph+2.3*u))**5
  S[:,:,2]+=.004*np.cos(ph*7+.55)*(1-u)**7
 S[:,:,0]+=relief*np.sin(ph);S[:,:,1]-=relief*np.cos(ph);
 Q=Q0.copy();Q[:14688]=S.reshape(-1,3)
 if n>14688:
  D=Q[14688:].reshape(257,73,3);blend=42;w=(1-sm(np.linspace(0,1,blend)))[:,None]
  D[:blend,:,0]*=1-.24*scale*w;D[:blend,:,1]=cy[-1]+(D[:blend,:,1]-cy[-1])*(1-.24*scale*w)
 bt=BVHTree.FromPolygons(Q.tolist(),ff,all_triangles=False,epsilon=0);s=len([(i,j)for i,j in bt.overlap(bt)if i<j and not sets[i]&sets[j]]);cross={k:len(bt.overlap(v))for k,v in other.items()}
 print(scale,s,cross,flush=True);return Q,s,cross
attempt=[];selected=None
for s in [1,.8,.65,.5,.35,.25,.15]:
 Q,ss,cr=trial(s);attempt.append(dict(scale=s,self_pairs=ss,cross=cr))
 if ss+sum(cr.values())==0:selected=(s,Q,ss,cr);break
if selected is None:raise RuntimeError('No clean silhouette candidate')
s,Q,ss,cr=selected;N=P.copy();N[a:a+n]=Q
source=rec['geometrySHA'];rec['geometrySHA']=hashlib.sha256(N.tobytes()+T.tobytes()).hexdigest();rec['role']=role+'_art_drape_trial_v3'
np.savez_compressed(o/'geometry.npz',p=N,c=C,tri=T);json.dump(rec,open(o/'native.json','w'),indent=1)
report=dict(role=role,source_sha=source,selected_sha=rec['geometrySHA'],scale=s,changed_vertices=int(np.count_nonzero(np.linalg.norm(N-P,axis=1)>1e-8)),max_displacement_m=float(np.max(np.linalg.norm(N-P,axis=1))),attempts=attempt,scope='static exact altered cloth only; sketch candidate');json.dump(report,open(o/'art_drape_trial_QA.json','w'),indent=2)
