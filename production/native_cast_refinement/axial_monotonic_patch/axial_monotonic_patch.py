"""Native actual robe ring re-fit: preserve radius/pleat DNA and enforce coherent
angular and vertical order where the solver folded its own surface."""
import pathlib,sys,numpy as np,json
# Use exact current actual mesh and same native physical envelope helpers, not replacement geometry.
p=pathlib.Path(__file__).with_name('axial_generic_hull_layered.py');exec(compile(p.read_text().split('rows=[]')[0],str(p),'exec'))
arg=sys.argv[sys.argv.index('--')+1:];source=pathlib.Path(arg[2]);sel=[1,7,13,19,25,31,37,43,49]
ref=V0.reshape(NR,NC,3);c0=ref[:,:,:2].mean(1);theta0=np.arctan2(ref[:,:,1]-c0[:,None,1],ref[:,:,0]-c0[:,None,0]);rows=[]
def structured(Q,blend_angle=.5,zmin=.00035):
 R=Q.reshape(NR,NC,3).copy();C=R[:,:,:2].mean(1);D=R[:,:,:2]-C[:,None,:];r=np.linalg.norm(D,axis=2);th=np.arctan2(D[:,:,1],D[:,:,0])
 delta=np.angle(np.exp(1j*(th-theta0)));phase=np.angle(np.mean(np.exp(1j*delta),axis=1));desired=theta0+phase[:,None];adj=np.angle(np.exp(1j*(desired-th)))
 A=th+blend_angle*adj;R[:,:,:2]=C[:,None,:]+r[:,:,None]*np.stack((np.cos(A),np.sin(A)),axis=2)
 z=R[:,:,2].copy()
 for _ in range(10):
  for i in range(NR-1):
   err=np.maximum(0,z[i]+zmin-z[i+1]);z[i]-=.5*err;z[i+1]+=.5*err
  for i in reversed(range(NR-1)):
   err=np.maximum(0,z[i]+zmin-z[i+1]);z[i]-=.5*err;z[i+1]+=.5*err
 R[:,:,2]=z
 return R.reshape(-1,3)
for f in sel:
 s.frame_set(f);bpy.context.view_layer.update();B,BF,BE=geom(body);bt=tree(B,BF);Q=np.load(source/(f'hull_qa_f{f:03}.npz'))['lower'].astype(float);base=Q.copy()
 def count(X):
  t=tree(X,F);p=[set(t.overlap(bt)),selfpairs(t,FS)];return [len(k)for k in p],p
 old,p0=count(Q);best=(sum(old),Q.copy(),old)
 for a0 in [.35,.70,1.]:
  for margin in [.00025,.0008,.0015]:
   W=structured(base,a0,margin);W=radial_envelope(W,B,BE)
   for it in range(45):
    c,p1=count(W)
    if sum(c)<best[0]:best=(sum(c),W.copy(),c)
    if not sum(c):break
    if p1[0]:W=proj(W,F,E,bt,p1[0],clear=.004,spread=3)
    if p1[1]:
     m=np.zeros(len(W))
     for i,j in p1[1]:m[list(F[i])+list(F[j])]=1
     for _ in range(3):m=np.maximum(m,.60*lapfun(E,len(W))(np.repeat(m[:,None],3,axis=1))[:,0])
     W+=.26*(lapfun(E,len(W))(W)-W)*m[:,None]
     W=structured(W,.35,margin)
   if not best[0]:break
  if not best[0]:break
 score,Q,after=best
 rec={'frame':f,'before':old,'after':after,'order':['body','self'],'max_shift_mm':float(np.linalg.norm(Q-base,axis=1).max()*1000)};rows.append(rec);print(rec,flush=True);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),lower=Q.astype('f'))
out.write_text(json.dumps({'frames':rows,'scope':'only actual lower body/self; rerun outer sash after new support'},indent=2))
