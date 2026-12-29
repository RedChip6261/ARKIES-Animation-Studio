"""Actual layered tunic/leg fabric repair. Correct inherited leg drag in
whole tunic; carry sewn border with measured native triangle displacement."""
import bpy,numpy as np,pathlib,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,proj
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]);s=bpy.context.scene
objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
get=lambda key:next(o for o in objs if key in o.name.lower())
body=get('integrated cc0 body');tunic=get('flared continuous woven tunic');pants=get('physically separated leg fabric');hem=get('hem woven border')
arm=next(o for o in s.objects if o.type=='ARMATURE');pelvis=next(b for b in arm.pose.bones if b.name.lower().replace('-','')=='pelvis')
s.frame_set(1);bpy.context.view_layer.update();T0,TF,TE=geom(tunic);P0,PF,PE=geom(pants);M0=(arm.matrix_world@pelvis.matrix).copy()
TFs=[set(x)for x in TF];PFs=[set(x)for x in PF]
z=T0[:,2];h=(z-z.min())/max(z.max()-z.min(),1e-8)
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
blend=sm((h-.55)/.40);mob=1-.9*sm((h-.9)/.1)
def membr(q,ref,e,mobility):
 ei,ej=e.T;r=np.linalg.norm(ref[ej]-ref[ei],axis=1);deg=np.maximum(np.bincount(np.r_[ei,ej],minlength=len(q)),1)
 for _ in range(3):
  d=q[ej]-q[ei];l=np.linalg.norm(d,axis=1);delta=l-np.clip(l,r*.83,r*1.17);delta[r<.0005]=0;v=d*(np.clip(delta,-.008,.008)/np.maximum(l,1e-8))[:,None]*.5
  sh=np.column_stack([np.bincount(ei,weights=v[:,k],minlength=len(q))-np.bincount(ej,weights=v[:,k],minlength=len(q))for k in range(3)])
  q=q+.7*sh/deg[:,None]*mobility[:,None]
 return q
def transport(V,Q,F,H):
 tris=[]
 for f in F:
  tris.extend((f[0],f[i],f[i+1])for i in range(1,len(f)-1))
 t=BVHTree.FromPolygons(V.tolist(),tris,all_triangles=True);Hd=H.copy()
 for i,p in enumerate(H):
  loc,n,idx,dist=t.find_nearest(Vector(p));a,b,c=tris[idx];A,B,C=V[[a,b,c]];v0=B-A;v1=C-A;v2=np.array(loc)-A;d00=v0@v0;d01=v0@v1;d11=v1@v1;d20=v2@v0;d21=v2@v1;den=d00*d11-d01*d01
  if abs(den)<1e-14:continue
  wb=np.clip((d11*d20-d01*d21)/den,0,1);wc=np.clip((d00*d21-d01*d20)/den,0,1);wa=max(0,1-wb-wc);ww=np.array([wa,wb,wc]);ww/=max(ww.sum(),1e-8)
  Hd[i]+=ww@(Q[[a,b,c]]-V[[a,b,c]])
 return Hd
rows=[]
for f in (1,7,13,19,25,31,37,43,49):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);T,_,_=geom(tunic);P,_,_=geom(pants);H,HF,HE=geom(hem);bt=tree(B,BF);HFset=[set(x)for x in HF]
 def count(U,V):
  tt=tree(U,TF);pt=tree(V,PF);p=[set(tt.overlap(bt)),set(pt.overlap(bt)),set(tt.overlap(pt)),selfpairs(tt,TFs),selfpairs(pt,PFs)];return [len(x)for x in p],p
 before,_=count(T,P);M=np.array((arm.matrix_world@pelvis.matrix)@M0.inverted());w=T0@M[:3,:3].T+M[:3,3]
 U=w*(1-blend[:,None])+T*blend[:,None];V=P.copy();raw,_=count(U,V);best=(sum(raw),U.copy(),V.copy(),raw)
 for it in range(30):
  c,p=count(U,V)
  if sum(c)<best[0]:best=(sum(c),U.copy(),V.copy(),c)
  if sum(c)==0:break
  U=membr(U,T0,TE,mob);V=membr(V,P0,PE,np.ones(len(V)))
  X=proj(U,TF,TE,bt,p[0],clear=.004,spread=3);U+=(X-U)*mob[:,None]
  V=proj(V,PF,PE,bt,p[1],clear=.003,spread=3)
  pt=tree(V,PF);X=proj(U,TF,TE,pt,p[2],clear=.004,spread=3);U+=(X-U)*mob[:,None]
 score,U,V,after=best
 HH=transport(T,U,TF,H);pt=tree(V,PF);ht=tree(HH,HF)
 oldht=tree(H,HF);hem_before=[len(oldht.overlap(bt)),len(oldht.overlap(tree(P,PF)))]
 hb=[set(ht.overlap(bt)),set(ht.overlap(pt))]
 # A supported woven border should follow its parent; tiny body/inner gaps
 # are corrected along actual surface normals, without removing trim.
 bestH=(sum(map(len,hb)),HH.copy(),[len(x)for x in hb])
 for it in range(8):
  if bestH[0]==0:break
  HH=proj(HH,HF,HE,bt,hb[0],clear=.002,spread=2)
  HH=proj(HH,HF,HE,pt,hb[1],clear=.002,spread=2)
  ht=tree(HH,HF);hb=[set(ht.overlap(bt)),set(ht.overlap(pt))]
  if sum(map(len,hb))<bestH[0]:bestH=(sum(map(len,hb)),HH.copy(),[len(x)for x in hb])
 row={'frame':f,'core_order':['tunic_body','pants_body','tunic_pants','tunic_self','pants_self'],'before':before,'coherent':raw,'after':after,'hem_body_pants_before':hem_before,'hem_body_pants_after':bestH[2],'max_tunic_raw_pose_shift_mm':float(np.linalg.norm(U-T,axis=1).max()*1000)}
 rows.append(row);print(row,flush=True);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),tunic=U.astype('f'),pants=V.astype('f'),hem=bestH[1].astype('f'))
out.write_text(json.dumps({'frames':rows,'scope':'native tunic, pants and attached hem only; shoulder drape and artistic approval separate'},indent=2))
