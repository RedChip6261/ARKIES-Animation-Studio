"""Re-seat the native rigid scroll case and connected strap against solved waist.
No source garment or accessory topology removed. Per-pose world geometry."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def fit_case(C,CF,A,AF,S,SF):
 # Outer sari actual waist/hip surface; case on positive-X side.
 st=BVHTree.FromPolygons(S.tolist(),SF,all_triangles=False)
 def gap(p):
  h,_,_,_=st.ray_cast(Vector((p[0]+.6,p[1],p[2])),Vector((-1,0,0)),1.2)
  return float(p[0]-h.x) if h is not None and h.x>0 else np.nan
 g=np.array([gap(p)for p in C]);valid=np.isfinite(g)
 if valid.sum()<len(C)*.35: return C,A,{'status':'missing lateral skirt support'}
 # Keep rigid case clear of cloth; top strap seats against true wrap.
 shift=float(np.clip(.002-np.nanmin(g),-.12,.06))
 C1=C.copy();C1[:,0]+=shift
 z=A[:,2];lo=float(z.min());hi=float(z.max());t=np.clip((z-lo)/max(hi-lo,.001),0,1);t=t*t*(3-2*t)
 anchor=A[z>hi-.012];g2=np.array([gap(p)for p in anchor]);valid2=np.isfinite(g2)
 top=float(np.clip(.0012-np.nanmin(g2),-.12,.06))if valid2.any()else shift
 A1=A.copy();A1[:,0]+=(1-t)*shift+t*top
 ct=BVHTree.FromPolygons(C1.tolist(),CF,all_triangles=False);at=BVHTree.FromPolygons(A1.tolist(),AF,all_triangles=False)
 c1=ct.overlap(st);a1=at.overlap(st)
 # support distance, not artistic approval. Bottom and top are intentional
 # contact points; the case should not penetrate the dress.
 toppts=A1[z>hi-.012]
 lowerpts=A1[z<lo+.012]
 def mn(T,points):
  d=[T.find_nearest(Vector(p))[3]for p in points];return float(min(x for x in d if x is not None)*1000)
 return C1,A1,{'status':'fitted','case_shift_mm':shift*1000,'strap_top_shift_mm':top*1000,'case_sari_pairs':len(c1),'strap_sari_pairs':len(a1),'strap_top_support_gap_mm':mn(st,toppts),'strap_bottom_case_gap_mm':mn(ct,lowerpts)}
