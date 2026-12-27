import os
from pathlib import Path
import numpy as np,json
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
P=Path(os.environ['ARKIES_AMMAMMA_STUDIO']).resolve()
D=np.load(P/'work/actor.npz');meta=json.load(open(P/'work/parts.json'));m=meta['sections'];p=D['xyz'];c=D['tint']
def sm(a,b,x):
 q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def get(i,q=p):_,a,n,*_=m[i];return q[a:a+n]
# Tailored skirt: periodic quad-loft instead of overlapping radial wrap endpoints.
old=get(4).reshape(420,75,3);oldc=get(4,c).reshape(420,75,3)
cen=.028;theta0=.72;theta=theta0+2*np.pi*np.arange(420)/420
shape=np.empty_like(old);colors=np.empty_like(oldc)
for j in range(75):
 q=old[:,j];a=(np.arctan2(q[:,1]-cen,q[:,0])-theta0)%(2*np.pi);r=np.hypot(q[:,0],q[:,1]-cen)
 # Use ordered single circumference; later duplicate wrap samples are excluded.
 inds=np.argsort(a[:391]);aa=a[inds];aa=np.r_[aa[-1]-2*np.pi,aa,aa[0]+2*np.pi]
 vals=np.column_stack([r,q[:,2],oldc[:,j]])[inds];vals=np.vstack([vals[-1],vals,vals[0]])
 v=np.stack([np.interp(theta-theta0,aa,vals[:,i])for i in range(5)],1)
 # Keep the measured near-front and side radial fold silhouette, but smooth axial spacing.
 radius=v[:,0];z=v[:,1]
 # Gradual shrink only behind body. Radial reparameterization maintains one point per angle, height.
 yy=cen+np.sin(theta)*radius
 d=np.maximum(0,yy-.180)*.78
 radius-=d*np.maximum(np.sin(theta),0)
 shape[:,j]=np.stack([np.cos(theta)*radius,cen+np.sin(theta)*radius,z],1);colors[:,j]=v[:,2:]
# Guarantee ordered height loops; blend measured wave toward smooth rig-compatible rings.
z=shape[:,:,2];med=np.median(z,axis=0)
z=.25*z+.75*med[None,:]
for j in range(1,75):z[:,j]=np.maximum(z[:,j],z[:,j-1]+.0003)
shape[:,:,2]=z
# Exact body lower bound on skirt radius in rest pose for trunk/limbs; hands excluded.
w=D['weights0'];rig=meta['rig'];cols=[i for i,k in enumerate(rig)if i<w.shape[1] and any(key in k for key in ('spine','pelvis','thigh','shin','foot'))]
body=get(0)[w[:,cols].sum(1)>.55];ba=np.arctan2(body[:,1]-cen,body[:,0]);br=np.hypot(body[:,0],body[:,1]-cen)
a=(ba-theta0)%(2*np.pi)
coords=np.column_stack([a*.16,body[:,2]])
coords=np.vstack([coords,coords+[-2*np.pi*.16,0],coords+[2*np.pi*.16,0]])
br=np.tile(br,3);tree=cKDTree(coords)
queries=np.stack(np.broadcast_arrays((theta[:,None]-theta0)*.16,z),-1).reshape(-1,2)
neighbors=tree.query_ball_point(queries,.028)
desired=np.hypot(shape[:,:,0],shape[:,:,1]-cen).ravel()
low=np.array([max(br[js])+.009 if js else 0 for js in neighbors])
radius=np.maximum(desired,low).reshape(420,75)
shape[:,:,0]=np.cos(theta)[:,None]*radius;shape[:,:,1]=cen+np.sin(theta)[:,None]*radius
# Rear pallu reconstructed as a continuous loft from preserved shoulder row 210.
# The front panel and all shoulder rows are unchanged. Rows are original material parameter lines.
oldp=get(2).reshape(301,101,3);newp=oldp.copy()
nodes=np.array([210,220,230,240,250,260,270,280,290,300])
center=np.array([oldp[210,:,1].mean(),.133,.142,.152,.180,.204,.218,.216,.210,.207])
fun=PchipInterpolator(nodes,center)
for i in range(211,301):
 row=oldp[i];base=row[:,1].mean();blend=sm(210,232,i)
 # Preserve folded cross-section and authored border contour. New row center follows gravity.
 newp[i,:,1]=fun(i)+(row[:,1]-base)*(1-.30*blend)
# Correct the old twisted waist-wrap tail (all 335 existing pallu self-pairs
# lie in rows 0..36). Construct a monotonic angular strip, not a per-frame warp.
# The upper-front panel begins at row 43 and remains byte-identical.
join=43
end=oldp[join];ae=np.unwrap(np.arctan2(end[:,1]-cen,end[:,0]))
aend=float(np.median(ae));ue=np.linspace(0,1,101)
rr=np.hypot(end[:,0],end[:,1]-cen)
# Each azimuth/height samples the actual fitted periodic skirt surface.
def skirtr(ang,zz):
 f=((ang-theta0)%(2*np.pi))*420/(2*np.pi);i0=np.floor(f).astype(int)%420;i1=(i0+1)%420;mix=(f-i0)
 out=[]
 for k,(i,j,t,z) in enumerate(zip(i0,i1,mix,zz)):
  rp0=np.hypot(shape[i,:,0],shape[i,:,1]-cen);rp1=np.hypot(shape[j,:,0],shape[j,:,1]-cen)
  out.append((1-t)*np.interp(z,shape[i,:,2],rp0)+t*np.interp(z,shape[j,:,2],rp1))
 return np.array(out)
for i in range(join):
 t=i/join
 # continuous strip with increasing angle, correct vertical edge order throughout
 az=aend-1.17*(1-t)+sm(0,1,t)*(ae-aend)
 zz=(1-t)*(.925+.073*ue)+t*end[:,2]
 # true cloth thickness/ease and articulated-pose allowance along tucked edge
 target=skirtr(az,zz)+.018+.004*np.sin(ue*7*np.pi)
 taper=sm(.78,1,t)
 radius=(1-taper)*target+taper*rr
 newp[i]=np.stack([np.cos(az)*radius,cen+np.sin(az)*radius,zz],1)
# Clearance across waistband in the free rear tail in representative poses.
for i in range(235,281):
 newp[i,:,1]+=.015*np.exp(-((i-255)/13.5)**2)*sm(235,240,i)*sm(281,275,i)
# Transfer brocade appliques from sculpted source grid to new surface without repainting.
def pallu_decor():
 a=get(3);orig=oldp.reshape(-1,3);new=newp.reshape(-1,3)
 dist,idx=cKDTree(orig).query(a,k=6);wt=1/(dist*dist+1.e-9);delta=np.sum((new-orig)[idx]*wt[...,None],1)/wt.sum(1)[:,None]
 return a+delta
def skirt_decor():
 a=get(5);aa=(np.arctan2(a[:,1]-cen,a[:,0])-theta0)%(2*np.pi)
 # Source nearest cloth vertex supplies original vertical UV, new angular coordinate is actual ray.
 dist,idx=cKDTree(old.reshape(-1,3)).query(a,k=4);j=(idx%75).astype(float);wt=1/(dist*dist+1.e-9)
 uf=np.sum(j*wt,1)/np.sum(wt,1);rf=aa*(420/(2*np.pi))
 i0=np.floor(rf).astype(int)%420;i1=(i0+1)%420;j0=np.floor(uf).astype(int).clip(0,74);j1=np.minimum(j0+1,74)
 ti=(rf-i0)[:,None];tj=(uf-j0)[:,None]
 near=(shape[i0,j0]*(1-tj)+shape[i0,j1]*tj)*(1-ti)+(shape[i1,j0]*(1-tj)+shape[i1,j1]*tj)*ti
 # Lift applique slightly along radial outward normal; retain original sampled height deviation.
 r0=np.hypot(a[:,0],a[:,1]-cen);ri=np.hypot(old.reshape(-1,3)[idx[:,0],0],old.reshape(-1,3)[idx[:,0],1]-cen)
 offset=(r0-ri).clip(-.005,.006)
 nr=np.hypot(near[:,0],near[:,1]-cen)+np.maximum(.0012,offset)
 return np.column_stack([np.cos(aa+theta0)*nr,cen+np.sin(aa+theta0)*nr,a[:,2]+near[:,2]-old.reshape(-1,3)[idx[:,0],2]])
np.savez_compressed('quad_trial/design.npz',pallu=newp.reshape(-1,3),mango=pallu_decor(),skirt=shape.reshape(-1,3),hem=skirt_decor(),skirtcolor=colors.reshape(-1,3))
print('quad design generated',shape.shape,newp.shape)
