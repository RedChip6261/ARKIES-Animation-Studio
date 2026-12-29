"""Pelvis-coherent native animation test: deterministic C++ modal cloth + actual posed body
envelope and collision projection. Every tested mesh keeps original vertices.
This is a verification candidate, not production output."""
import bpy,numpy as np,sys,pathlib,struct,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,proj,selfrelax,fit_lower_pallu,fit_supported_pallu
from solve_ila_case import fit_case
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
case=next((o for o in objs if 'hip scroll case' in o.name.lower() and 'strap' not in o.name.lower()),None)
strap=next((o for o in objs if 'hip scroll case strap' in o.name.lower()),None)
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
# Reference cloth is the actual saved frame-one mesh, not generated primitive.
# Pelvis-local motion of free fabric prevents shin bones dragging skirt rings
# in the direction of one leg. Upper rows retain the driven waist support.
scene.frame_set(scene.frame_start);bpy.context.view_layer.update()
arm=next(o for o in scene.objects if o.type=='ARMATURE')
refP=(arm.matrix_world@arm.pose.bones['pelvis'].matrix).copy()
refS,refSF,refSE=geom(sari)
def smoothstep(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def coherent_base(S):
 P=arm.matrix_world@arm.pose.bones['pelvis'].matrix
 M=np.array(P@refP.inverted());world=refS@M[:3,:3].T+M[:3,3]
 # Free skirt follows waist transform, does not cling to a moving shin.
 t=smoothstep((np.arange(102)-76)/24)
 blend=np.repeat(t,144)
 q=S.copy()
 q[:14688]=world[:14688]*(1-blend[:,None])+S[:14688]*blend[:,None]
 # Preserve upper pallu shoulder and waist support; free lower hanging
 # part follows coherent skirt instead of individual leg skin weights.
 p=refS[14688:];w=(1-smoothstep((p[:,2]-.66)/.28))
 # Keep top length-root connections unchanged.
 row=np.repeat(np.arange(257),73);w*=smoothstep((row-5)/12)
 q[14688:]=world[14688:]*w[:,None]+S[14688:]*(1-w[:,None])
 return q
# Native edge-length constraints regularize localized triangle pinching,
# while physical waist/shoulder anchors retain the source design.
edge=refSE.astype(np.int64);ei,ej=edge.T
rest=np.linalg.norm(refS[ej]-refS[ei],axis=1);degree=np.maximum(np.bincount(np.r_[ei,ej],minlength=len(refS)),1)
mobility=np.ones(len(refS))
mobility[:14688]=np.repeat(1-.88*smoothstep((np.arange(102)-94)/7),144)
# Keep physical shoulder and tether roots, but allow inner pallu to drape.
r0=np.repeat(np.arange(257),73);mobility[14688:]=.25+.75*smoothstep((r0-3)/14)
def membrane(Q,steps=4):
 Q=Q.copy()
 for step in range(steps):
  delta=Q[ej]-Q[ei];L=np.linalg.norm(delta,axis=1)
  # Prevent sharp material stretch/compression; leave modest woven give.
  desired=np.clip(L,rest*.83,rest*1.17)
  error=L-desired;error[rest<.0005]=0.
  vec=delta*(np.clip(error,-.012,.012)/np.maximum(L,1e-9))[:,None]*.5
  d=np.column_stack([np.bincount(ei,weights=vec[:,k],minlength=len(Q))-np.bincount(ej,weights=vec[:,k],minlength=len(Q))for k in range(3)])
  Q+=.85*d/degree[:,None]*mobility[:,None]
 return Q
def strain_score(Q):
 L=np.linalg.norm(Q[ej]-Q[ei],axis=1);ok=rest>.001;ratio=L[ok]/rest[ok]
 return float(np.mean(np.maximum(0,ratio-1.25)**2+np.maximum(0,.75-ratio)**2))
records=[]
sel=next((x[7:]for x in args if x.startswith('frames=')),None)
indices=[int(x)-1 for x in sel.split(',')]if sel else range(n)if full else sorted(set([0,6,12,18,24,30,36,42,n-1]))
for i in indices:
 scene.frame_set(scene.frame_start+i);bpy.context.view_layer.update()
 B,BF,BE=geom(body);U,UF,UE=geom(choli);S,SF,SE=geom(sari);bt=tree(B,BF);G=[set(f)for f in UF];F=[set(f)for f in SF]
 def count(U,S):
  ut=tree(U,UF);st=tree(S,SF)
  return ut,st,(set(ut.overlap(bt)),set(st.overlap(bt)),set(st.overlap(ut)),selfpairs(ut,G),selfpairs(st,F))
 def scores(x):return [len(v)for v in x]
 _,_,base=count(U,S)
 Q=modal_grid(coherent_base(S),drive[i]);Q=ring_envelope(Q,bt);Q=fit_lower_pallu(Q,SF);C0=U.copy();S0=Q.copy();ut,st,raw=count(U,Q);best=(sum(scores(raw)),strain_score(Q),U.copy(),Q.copy(),scores(raw));hist=[]
 for it in range(40):
  ut,st,(cb,sb,cp,cs,ss)=count(U,Q);c=scores((cb,sb,cp,cs,ss));hist.append(c)
  strain=strain_score(Q)
  if (sum(c),strain)<best[:2]:best=(sum(c),strain,U.copy(),Q.copy(),c)
  # We keep optimizing strain even after a zero-contact candidate; if a
  # later relaxation introduces a contact the best feasible state is kept.
  if sum(c)==0 and it>=23 and strain<=.0002:break
  Q=membrane(Q,4)
  if ss:Q=fit_lower_pallu(Q,SF)
  U=proj(U,UF,UE,bt,cb,clear=.0035,spread=3)
  ut=tree(U,UF)
  Q=proj(Q,SF,SE,bt,sb,clear=.004,spread=4)
  Q=proj(Q,SF,SE,ut,cp,clear=.0035,spread=4)
  if it%4==0 and sb:Q=ring_envelope(Q,bt)
  Q=selfrelax(Q,SF,SE,selfpairs(tree(Q,SF),F),F)
  if cs:U=selfrelax(U,UF,UE,cs,G)
 no,strain,U1,Q1,result=best
 rec={'frame':i+scene.frame_start,'baseline':scores(base),'coherent_modal_envelope':scores(raw),'solved':result,'passed':sum(result)==0,'edge_strain_score':strain,'iters':hist,'max_native_sari_delta_mm':float(np.linalg.norm(Q1-S,axis=1).max()*1000),'max_choli_delta_mm':float(np.linalg.norm(U1-C0,axis=1).max()*1000)}
 extra={}
 if case and strap:
  CV,CF,CE=geom(case);AV,AF,AE=geom(strap);C1,A1,ar=fit_case(CV,CF,AV,AF,Q1,SF)
  ct=tree(C1,CF);at=tree(A1,AF);ut=tree(U1,UF)
  ar.update({'case_body_pairs':len(ct.overlap(bt)),'strap_body_pairs':len(at.overlap(bt)),'case_choli_pairs':len(ct.overlap(ut)),'strap_choli_pairs':len(at.overlap(ut))})
  rec['accessory']=ar;extra={'case':C1.astype('f'),'strap':A1.astype('f')}
 else:rec['accessory']={'status':'not-applicable'}
 records.append(rec);print(rec['frame'],rec['baseline'],'->',rec['coherent_modal_envelope'],'->',result,'PASS',rec['passed'],flush=True)
 np.savez_compressed(out.parent/(out.stem+f'_f{i+1:03}.npz'),choli=U1.astype('f'),sari=Q1.astype('f'),**extra)
out.write_text(json.dumps({'actual_native_source':bpy.data.filepath,'frames':records,'passed':sum(x['passed']for x in records),'tested':len(records),'scope':'actual evaluated native walk motion sample; not production approved'},indent=2))
