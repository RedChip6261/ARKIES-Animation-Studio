"""Optional native-geometry hand refinement for the exact Episode2 composition.
Append new vertices after the model; replace only the original actor body triangle section.
Contact anchors are exact identity rows. Restore original without editing saved source.
"""
import numpy as np
from pathlib import Path
from scipy.sparse import load_npz
DIR=Path(__file__).resolve().parent
M=load_npz(DIR/'hand_refinement_map.npz');pack=np.load(DIR/'hand_refinement_native.npz');F=pack['tri'];n=M.shape[1]
def apply(p,tri,col,start):
 q=p[start:start+n];v=M@q;c=M@col[start:start+n]
 orig_n=len(p);P=np.vstack([p,v[n:]]);C=np.vstack([col,c[n:]])
 P[start:start+n]=v[:n];C[start:start+n]=c[:n]
 keep=~(((tri[:,:3]>=start)&(tri[:,:3]<start+n)).all(1))
 flags=tri[~keep][0,3:];new=np.zeros((len(F),7),'i4');new[:,:3]=np.where(F<n,F+start,F-n+orig_n);new[:,3:]=flags
 T=np.vstack([tri[keep],new])
 return P.astype('f'),T.astype('i4'),C.astype('f')
