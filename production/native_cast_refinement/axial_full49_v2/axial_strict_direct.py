"""Repair native ring folding via single ordered circumferential turn.
Retains each source vertex, radius, vertical pleat offset and garment rig."""
import pathlib,sys,numpy as np,json
p=pathlib.Path(__file__).with_name('axial_generic_hull_layered.py');exec(compile(p.read_text().split('rows=[]')[0],str(p),'exec'))
arg=sys.argv[sys.argv.index('--')+1:];source=pathlib.Path(arg[2]);sel=[int(x) for x in arg[1].split(',')]
ref=V0.reshape(NR,NC,3);c0=ref[:,:,:2].mean(1)
theta0=np.arctan2(ref[:,:,1]-c0[:,None,1],ref[:,:,0]-c0[:,None,0])
d0=np.angle(np.exp(1j*(np.roll(theta0,-1,axis=1)-theta0)))
sign=np.sign(np.median(d0));assert sign!=0
k=np.arange(NC)*2*np.pi*sign/NC
# Determine single stable initial phase from upper ring, where fitting is anchored.
phase0=np.angle(np.mean(np.exp(1j*(theta0-k[None,:])),axis=1))
phase0=np.unwrap(phase0)
print('angle sign',sign,'total reference absolute angle',abs(d0).sum(1).max(),flush=True)
rows=[]
def strict(Q,zblend,phaseblend):
 R=Q.reshape(NR,NC,3).copy();C=R[:,:,:2].mean(1);D=R[:,:,:2]-C[:,None,:];r=np.linalg.norm(D,axis=2)
 th=np.arctan2(D[:,:,1],D[:,:,0]);phase=np.unwrap(np.angle(np.mean(np.exp(1j*(th-k[None,:])),axis=1)))
 # Preserve the measured orientation at the fitted waist; lower rows
 # remain in their original authored winding rather than a double turn.
 phase=phase*(1-phaseblend)+(phase[-1]+phase0-phase0[-1])*phaseblend
 for _ in range(6):phase[1:-1]=.6*phase[1:-1]+.2*phase[:-2]+.2*phase[2:]
 A=phase[:,None]+k[None,:]
 R[:,:,:2]=C[:,None,:]+r[:,:,None]*np.stack((np.cos(A),np.sin(A)),axis=2)
 z=R[:,:,2].copy();mean=z.mean(1);v=z-mean[:,None]
 # Keep actual draped hem/waist vertical profile; gradually regularize
 # axial order of ring layers to avoid their own folds.
 lo=float(mean[0]);hi=float(mean[-1]);assert hi>lo
 order=np.maximum.accumulate(mean);step=(hi-lo)/(NR-1);order=(order-lo)*((hi-lo)/max(order[-1]-lo,1e-9))+lo
 order=.65*order+.35*np.linspace(lo,hi,NR)
 z=order[:,None]+v*(1-zblend)
 for i in range(NR-1):
  bad=z[i]+.00020-z[i+1];z[i+1]+=np.maximum(bad,0)
 R[:,:,2]=z
 return R.reshape(-1,3)
for f in sel:
 s.frame_set(f);bpy.context.view_layer.update();B,BF,BE=geom(body);bt=tree(B,BF)
 cache=source/f'hull_qa_f{f:03}.npz'
 if cache.exists():base=np.load(cache)['lower'].astype(float)
 else:
  V,_,_=geom(lower);M=np.array((arm.matrix_world@pelvis.matrix)@P0.inverted());world=V0@M[:3,:3].T+M[:3,3];base=world*(1-blend[:,None])+V*blend[:,None]
 def count(X):
  t=tree(X,F);p=[set(t.overlap(bt)),selfpairs(t,FS)];return [len(k)for k in p],p
 old,p0=count(base);best=(sum(old),base.copy(),old,None)
 for zb in [.25,.65,1.]:
  for ph in [1.,.6,0.]:
   Q=radial_envelope(strict(base,zb,ph),B,BE)
   for it in range(15):
    c,pairs=count(Q);score=sum(c)
    if score<best[0]:best=(score,Q.copy(),c,[zb,ph,it])
    if not score:break
    if pairs[0]:Q=proj(Q,F,E,bt,pairs[0],clear=.004,spread=3)
    if pairs[1]:Q=strict(Q,min(1,zb+.25),1.)
   if not best[0]:break
  if not best[0]:break
 score,Q,after,params=best
 rec={'frame':f,'before':old,'after':after,'params':params,'max_shift_mm':float(np.linalg.norm(Q-base,axis=1).max()*1000),'mean_shift_mm':float(np.linalg.norm(Q-base,axis=1).mean()*1000)}
 rows.append(rec);print(rec,flush=True);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),lower=Q.astype('f'))
out.write_text(json.dumps({'frames':rows,'scope':'lower body and self only; visual review and layered sash rerun required'},indent=2))
