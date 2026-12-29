"""Native elder drape supported by actual repaired lower cloth, preserve shoulder."""
import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene;objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
get=lambda key:next(o for o in objs if key in o.name.lower())
body=get('integrated cc0 body');skirt=get('continuous axial quad skirt');drape=get('single continuous shoulder-to-back drape')
print([(o.name,len(o.data.vertices))for o in objs],flush=True)
s.frame_set(1);bpy.context.view_layer.update();R,RF,RE=geom(drape);DS=[set(f)for f in RF];lap=lapfun(RE,len(R));h=(R[:,2]-R[:,2].min())/(R[:,2].max()-R[:,2].min());mob=1-np.clip((h-.62)/.38,0,1)**2
rows=[]
for f in map(int,a[1].split(',')):
 s.frame_set(f);bpy.context.view_layer.update()
 B,BF,_=geom(body);S,SF,_=geom(skirt);Q=np.load(out.parent/('full_hull_qa_f%03d.npz'%f))['lower'].astype(float);D,_,_=geom(drape)
 bt=tree(B,BF);st=tree(Q,SF);rawt=tree(D,RF)
 def counts(X):
  t=tree(X,RF);p=[set(t.overlap(bt)),set(t.overlap(st)),selfpairs(t,DS)];return [len(x)for x in p],p
 before,p0=counts(D);V=D.copy();best=(sum(before),V.copy(),before)
 # Lower cloth is the support. Its externally oriented nearest-surface
 # normal moves an intersecting outer drape patch outward, not skirt inward.
 for i in range(35):
  c,p=counts(V)
  if sum(c)<best[0]:best=(sum(c),V.copy(),c)
  if sum(c)==0:break
  for T,pairs in zip((bt,st),p[:2]):
   if not pairs:continue
   VV=proj(V,RF,RE,T,pairs,clear=.0035,spread=4);V+=(VV-V)*mob[:,None]
  if p[2]:
   m=np.zeros(len(V))
   for j,k in p[2]:m[list(RF[j])+list(RF[k])]=1
   for _ in range(4):m=np.maximum(m,.65*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   V+=.18*(lap(V)-V)*m[:,None]*mob[:,None]
 score,V,after=best
 row={'frame':f,'before':before,'after':after,'order':['drape/body','drape/repaired_lower','drape/self'],'max_move_mm':float(np.linalg.norm(V-D,axis=1).max()*1000),'lower_body':len(st.overlap(bt))}
 print(row,flush=True);rows.append(row);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),drape=V.astype('f'))
out.write_text(json.dumps({'frames':rows,'scope':'native drape on repaired lower only; full wardrobe/visual not approved'},indent=2))
