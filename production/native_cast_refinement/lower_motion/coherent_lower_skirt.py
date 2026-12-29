"""Repair lower native axial garment after actual bone motion. Keep topology,
waist pinning and role-specific material/geometry; no hidden skin masks."""
import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,proj,lapfun
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]);s=bpy.context.scene
objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
body=next(o for o in objs if 'connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())or'01 • body and hands'in o.name.lower())
lower=next(o for o in objs if 'continuous axial quad skirt'in o.name.lower())
others=[o for o in objs if o!=lower and any(x in o.name.lower()for x in ['continuous fitted torso','fitted choli/tunic','single continuous shoulder-to-back drape','continuous shoulder and rear fabric','woven continuous sash','fitted cloth belt'])]
arm=next(o for o in s.objects if o.type=='ARMATURE');pelvis=next(b for b in arm.pose.bones if b.name.lower().replace('-','')=='pelvis')
s.frame_set(1);bpy.context.view_layer.update();V0,F,E=geom(lower);P0=(arm.matrix_world@pelvis.matrix).copy();FS=[set(f)for f in F]
z=V0[:,2];h=np.clip((z-z.min())/max(z.max()-z.min(),1e-6),0,1)
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
blend=sm((h-.70)/.28);mob=1-.9*sm((h-.9)/.10)
ei,ej=E.T;rest=np.linalg.norm(V0[ej]-V0[ei],axis=1);deg=np.maximum(np.bincount(np.r_[ei,ej],minlength=len(V0)),1)
good=rest>.001
def strain(q):
 l=np.linalg.norm(q[ej]-q[ei],axis=1)/np.maximum(rest,1e-9);r=l[good]
 return float(np.mean(np.maximum(0,r-1.25)**2+np.maximum(0,.75-r)**2))
def relax(Q):
 for _ in range(3):
  d=Q[ej]-Q[ei];l=np.linalg.norm(d,axis=1);delta=l-np.clip(l,rest*.83,rest*1.17);delta[rest<.0005]=0
  vec=d*(np.clip(delta,-.012,.012)/np.maximum(l,1e-9))[:,None]*.5
  shift=np.column_stack([np.bincount(ei,weights=vec[:,k],minlength=len(Q))-np.bincount(ej,weights=vec[:,k],minlength=len(Q))for k in range(3)])
  Q+=.8*shift/deg[:,None]*mob[:,None]
 return Q
rows=[]
for f in (1,7,13,19,25,31,37,43,49):
 s.frame_set(f);bpy.context.view_layer.update();V,ff,ee=geom(lower);B,BF,BE=geom(body);bt=tree(B,BF)
 obs=[('body',bt)]+[(o.name,tree(x,fs))for o in others for x,fs,e in [geom(o)]]
 def cnt(q):
  t=tree(q,F);pairs=[set(t.overlap(o))for n,o in obs];return [len(x)for x in pairs]+[len(selfpairs(t,FS))],pairs
 old,_=cnt(V);M=np.array((arm.matrix_world@pelvis.matrix)@P0.inverted());world=V0@M[:3,:3].T+M[:3,3]
 Q=world*(1-blend[:,None])+V*blend[:,None];raw,_=cnt(Q);best=(sum(raw),strain(Q),Q.copy(),raw)
 for it in range(34):
  c,pairs=cnt(Q);rate=strain(Q)
  if (sum(c),rate)<best[:2]:best=(sum(c),rate,Q.copy(),c)
  if it>=18 and sum(c)==0 and rate<.0003:break
  Q=relax(Q)
  for (n,t),p in zip(obs,pairs):
   if not p:continue
   X=proj(Q,F,E,t,p,clear=.004,spread=3);Q+=(X-Q)*mob[:,None]
  sp=selfpairs(tree(Q,F),FS)
  if sp:
   mask=np.zeros(len(Q))
   for a,b in sp:mask[list(F[a])+list(F[b])]=1
   lap=lapfun(E,len(Q))
   for _ in range(3):mask=np.maximum(mask,.55*lap(np.repeat(mask[:,None],3,1))[:,0])
   Q+=.20*(lap(Q)-Q)*mask[:,None]*mob[:,None]
 score,r,Q1,after=best
 rec={'frame':f,'against':[n for n,_ in obs]+['self'],'before':old,'coherent':raw,'after':after,'strain':r,'max_raw_pose_change_mm':float(np.linalg.norm(Q1-V,axis=1).max()*1000)}
 rows.append(rec);print(rec,flush=True)
 np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),lower=Q1.astype('f'))
out.write_text(json.dumps({'frames':rows,'lower_object':lower.name,'vertices':len(V0),'scope':'native lower garment only, other garment art and motion not approved'},indent=2))
