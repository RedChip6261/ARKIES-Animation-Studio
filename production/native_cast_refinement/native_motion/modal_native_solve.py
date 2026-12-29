"""Native animation test: deterministic C++ modal cloth + actual posed body
envelope and collision projection. Every tested mesh keeps original vertices.
This is a verification candidate, not production output."""
import bpy,numpy as np,sys,pathlib,struct,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,proj,selfrelax,fit_lower_pallu,fit_supported_pallu
from importlib.util import spec_from_file_location
# Only use the function definition from audit file; avoid its main loop.
s=pathlib.Path(__file__).with_name('modal_native_audit.py').read_text()
exec(s[s.index('def modal_grid('):s.index('records=[]')],globals())
args=sys.argv[sys.argv.index('--')+1:];inp=pathlib.Path(args[0]);out=pathlib.Path(args[1]);full='all' in args
with inp.open('rb')as f:
 n,R,C=struct.unpack('<3i',f.read(12));drive=np.fromfile(f,dtype='<f4').reshape(n,R,C,3)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
body=next(o for o in objs if 'integrated cc0 body' in o.name.lower())
choli=next(o for o in objs if 'fitted choli/tunic' in o.name.lower())
sari=next(o for o in objs if 'connected native woven' in o.name.lower())
scene=bpy.context.scene;assert n==scene.frame_end-scene.frame_start+1
def ring_envelope(S,bt):
 q=S.copy();r=S[:14688].reshape(102,144,3);d=np.zeros_like(r)
 for i in range(101):
  center=r[i].mean(0)
  for j in range(144):
   p=r[i,j];v=p-center;v[2]=0;rad=np.linalg.norm(v)
   if rad<.015:continue
   v/=rad;org=Vector((center[0]+v[0]*.55,center[1]+v[1]*.55,p[2]))
   hit,normal,idx,dist=bt.ray_cast(org,Vector((-v[0],-v[1],0)),1.1)
   if hit is None:continue
   rho=np.dot(np.array(hit)-center,v)
   gap=rho+.005-rad
   if .0<gap<.085:d[i,j]=v*min(.05,gap)
 for _ in range(4):
  d=.67*d+.165*np.roll(d,1,1)+.165*np.roll(d,-1,1)
  d[1:-1]=.72*d[1:-1]+.14*d[:-2]+.14*d[2:]
 q[:14688]+=d.reshape(-1,3);return q
records=[]
indices=range(n)if full else sorted(set([0,6,12,18,24,30,36,42,n-1]))
for i in indices:
 scene.frame_set(scene.frame_start+i);bpy.context.view_layer.update()
 B,BF,BE=geom(body);U,UF,UE=geom(choli);S,SF,SE=geom(sari);bt=tree(B,BF);G=[set(f)for f in UF];F=[set(f)for f in SF]
 def count(U,S):
  ut=tree(U,UF);st=tree(S,SF)
  return ut,st,(set(ut.overlap(bt)),set(st.overlap(bt)),set(st.overlap(ut)),selfpairs(ut,G),selfpairs(st,F))
 def scores(x):return [len(v)for v in x]
 _,_,base=count(U,S)
 Q=modal_grid(S,drive[i]);Q=ring_envelope(Q,bt);Q=fit_lower_pallu(Q,SF);C0=U.copy();S0=Q.copy();ut,st,raw=count(U,Q);best=(sum(scores(raw)),U.copy(),Q.copy(),scores(raw));hist=[]
 for it in range(26):
  ut,st,(cb,sb,cp,cs,ss)=count(U,Q);c=scores((cb,sb,cp,cs,ss));hist.append(c)
  if sum(c)==0:best=(0,U.copy(),Q.copy(),c);break
  if sum(c)<best[0]:best=(sum(c),U.copy(),Q.copy(),c)
  if ss:Q=fit_lower_pallu(Q,SF)
  U=proj(U,UF,UE,bt,cb,clear=.0035,spread=3)
  ut=tree(U,UF)
  Q=proj(Q,SF,SE,bt,sb,clear=.004,spread=4)
  Q=proj(Q,SF,SE,ut,cp,clear=.0035,spread=4)
  if it%4==0 and sb:Q=ring_envelope(Q,bt)
  Q=selfrelax(Q,SF,SE,selfpairs(tree(Q,SF),F),F)
  if cs:U=selfrelax(U,UF,UE,cs,G)
 no,U1,Q1,result=best
 rec={'frame':i+scene.frame_start,'baseline':scores(base),'modal_envelope':scores(raw),'solved':result,'passed':sum(result)==0,'iters':hist,'max_native_sari_delta_mm':float(np.linalg.norm(Q1-S,axis=1).max()*1000),'max_choli_delta_mm':float(np.linalg.norm(U1-C0,axis=1).max()*1000)}
 records.append(rec);print(rec['frame'],rec['baseline'],'->',rec['modal_envelope'],'->',result,'PASS',rec['passed'],flush=True)
 np.savez_compressed(out.parent/(out.stem+f'_f{i+1:03}.npz'),choli=U1.astype('f'),sari=Q1.astype('f'))
out.write_text(json.dumps({'actual_native_source':bpy.data.filepath,'frames':records,'passed':sum(x['passed']for x in records),'tested':len(records),'scope':'actual evaluated native walk motion sample; not production approved'},indent=2))
