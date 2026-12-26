"""New sewn upper pallu pattern on actual seated torso angular/height chart.
Explicitly routes entire cross-width above the measured right forearm corridor,
not per-vertex normal collision projection. Keep exact waist seam and shoulder boundary."""
import bpy,numpy as np,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
from scipy.spatial import ConvexHull
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
P=Path(__file__).resolve().parent;src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=bpy.data.objects['Seated coherent continuous saree surface'];shirt=bpy.data.objects['Seated coherent fitted maroon blouse'];ctrl=bpy.data.objects['Seated coherent continuous garment control surface'];seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
sv,sf,*_=evaluated(skin);SB=bvh(sv,sf);bv,bf,*_=evaluated(shirt);BB=bvh(bv,bf);SE=bvh(*evaluated(seat)[:2]);LG=[bvh(*evaluated(o)[:2])for o in legs];FL=bvh(*evaluated(floor)[:2])
def selfpairs(v,f):
 b=bvh(v,f);q=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);q=q[q[:,0]<q[:,1]];a=f[q[:,0]];c=f[q[:,1]]
 return q[~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))]
def stats(v,f):
 t=bvh(v,f);return {'skin':len(t.overlap(SB)),'self':len(selfpairs(v,f)),'layer':len(t.overlap(BB)),'seat':len(t.overlap(SE)),'legs':sum(len(t.overlap(q))for q in LG),'floor':len(t.overlap(FL))}
def setverts(o,v):
 mm=np.array(o.matrix_world,dtype=float);x=(v-mm[:3,3])@np.linalg.inv(mm[:3,:3]).T;o.data.vertices.foreach_set('co',x.astype(np.float32).ravel());o.data.update();bpy.context.view_layer.update()
v,f,n,e,_=evaluated(cloth,-1);row=np.empty(len(v),np.float32);cloth.data.attributes['source continuous row'].data.foreach_get('value',row)
ctrl.hide_viewport=False;att=ctrl.data.attributes.get('source continuous column')or ctrl.data.attributes.new(name='source continuous column',type='FLOAT',domain='POINT');att.data.foreach_set('value',np.tile(np.arange(41,dtype=np.float32),241));bpy.context.view_layer.update();_,_,_,_,d=evaluated(ctrl,0,True);col=np.empty(len(v),np.float32);d.attributes['source continuous column'].data.foreach_get('value',col);ctrl.hide_viewport=True
F=np.array([-.858,-.514,0]);F/=np.linalg.norm(F);L=np.cross([0,0,1],F);P0=np.array(r.pose.bones['pelvis'].head)
def xy(q):return np.c_[(q-P0)@F,(q-P0)@L]
orig_xy=xy(v);th=np.arctan2(orig_xy[:,1],orig_xy[:,0]);orig_rad=np.linalg.norm(orig_xy,axis=1)
# Original source strip chart is smooth in theta; unwrap 157 seam around -180°, preserve exact edges.
# Build explicit closed torso+blouse cross-sectional envelope; never include forearms or hands.
G={g.index:g.name for g in skin.vertex_groups}
noarm=np.array([sum(w.weight for w in x.groups if any(k in G[w.group]for k in ('upperarm','upper_arm','forearm','hand','finger')))<.2 for x in skin.data.vertices])
tr_skin=sv[sf[np.all(noarm[sf],axis=1)]];tr_bl=bv[bf][np.max(np.linalg.norm(xy(bv[bf].reshape(-1,3)).reshape(-1,3,2),axis=2),axis=1)<.27]
lower_faces=f[np.all(row[f]<156.99,axis=1)];tr_low=v[lower_faces]
zs=np.arange(.61,.931,.0025);angles=np.linspace(-math.pi,math.pi,1001);dirs=np.c_[np.cos(angles),np.sin(angles)]
def sections(tri,z):
 hit=tri[(tri[:,:,2].min(1)<=z)&(tri[:,:,2].max(1)>=z)];pts=[]
 for i,j in [(0,1),(1,2),(2,0)]:
  a=hit[:,i];b=hit[:,j];m=((a[:,2]-z)*(b[:,2]-z)<=0)&(np.abs(b[:,2]-a[:,2])>1e-8);a=a[m];b=b[m];u=(z-a[:,2])/(b[:,2]-a[:,2]);pts.append(xy(a+(b-a)*u[:,None]))
 return np.concatenate(pts,axis=0)
rad_rows=[]
for z in zs:
 pts=np.vstack([sections(tr_skin,z),sections(tr_bl,z),sections(tr_low,z)])
 if len(pts)<3:
  rad_rows.append(rad_rows[-1].copy());continue
 hull=ConvexHull(pts);A=hull.equations[:,:2];b=-hull.equations[:,2];d=A@dirs.T
 ratios=np.divide(b[:,None],d,out=np.full_like(d,np.inf),where=d>1e-8)
 rr=np.min(ratios,axis=0)
 # If the ray misses a section, retain the valid nearest angular envelope.
 valid=np.isfinite(rr)&(rr>0)&(rr<.6)
 if not np.all(valid):rr[~valid]=np.interp(angles[~valid],angles[valid],rr[valid])
 rad_rows.append(rr)
rad=np.array(rad_rows);rad=np.maximum(rad,gaussian_filter(rad,[1.3,2.0],mode=('nearest','wrap')))
def lookup(z,t):
 zi=np.clip(np.interp(z,zs,np.arange(len(zs))),0,len(zs)-1.00001);i=np.floor(zi).astype(int);u=zi-i;ti=np.clip(np.interp(t,angles,np.arange(len(angles))),0,len(angles)-1.00001);j=np.floor(ti).astype(int);k=ti-j
 return (1-u)*((1-k)*rad[i,j]+k*rad[i,j+1])+u*((1-k)*rad[np.minimum(i+1,len(zs)-1),j]+k*rad[np.minimum(i+1,len(zs)-1),j+1])

# Traditional diagonal front panel: route between actual torso and forearm, not above forearm.
# Use original continuous seam and shoulder row with a monotonic torso chart.
grid=np.array([157,160,164,168,172,176,180,184,188],float)
lo=np.array([.642,.646,.650,.655,.674,.699,.720,.736,.747]);hi=np.array([.662,.688,.726,.760,.791,.821,.844,.858,.870])
mask=(row>157)&(row<188);idx=np.flatnonzero(mask);u=row[idx];t=col[idx]/40.
blend=np.clip((u-157)/2,0,1)*np.clip((188-u)/2,0,1);blend=blend*blend*(3-2*blend)
z=PchipInterpolator(grid,lo)(u)+(PchipInterpolator(grid,hi)(u)-PchipInterpolator(grid,lo)(u))*t
# Actual radial cross-section enveloping the torso, not a fixed cylinder.
before=stats(v,f);trials=[];A=adjacency(len(v),e)
for margin in [.0035,.005,.007]:
 rho=lookup(z,th[idx])+margin+.001*(1+np.cos(t*math.pi*7))*(np.sin(np.pi*(u-157)/31)**2)
 pos=np.empty((len(idx),3));pos[:,0]=P0[0]+rho*(np.cos(th[idx])*F[0]+np.sin(th[idx])*L[0]);pos[:,1]=P0[1]+rho*(np.cos(th[idx])*F[1]+np.sin(th[idx])*L[1]);pos[:,2]=z
 x=v.copy();x[idx]=(1-blend[:,None])*v[idx]+blend[:,None]*pos
 # Shoulder loop/rear hip: smooth inward relaxation but maintain actual safe blouse/skin clearance.
 # Target actual folded cloth edge regions, not a global cloth scaling.
 bb=BB
 for region,amount in [((row>188)&(row<211)&(v[:,2]>.78),.0075),((row<157)&(np.abs(th)>2.)&(v[:,2]>.43)&(v[:,2]<.63),.008)]:
  ids=np.flatnonzero(region);d=np.zeros_like(x)
  for j in ids:
   a=SB.find_nearest(Vector(x[j]));b=bb.find_nearest(Vector(x[j]));q=a if a[3]<b[3] else b
   delta=np.array(q[0])-x[j];dist=np.linalg.norm(delta)
   if dist>.004:d[j]=delta*min(amount,dist-.0035)/dist
  mask2=region.astype(float)
  for k in range(4):d=.65*d+.35*(A@d);d[~region]=0.
  x+=d
 setverts(cloth,x);vv,ff,*_=evaluated(cloth);q=stats(vv,ff);p=stats(x,f);print('DIAGONAL',margin,p,q,flush=True);trials.append((q,p,x.copy(),margin))
 if not any(q.values())and not any(p.values()):break
best=min(trials,key=lambda a:(sum(a[0][k]for k in ['skin','layer','seat','legs','floor']),sum(a[1].values()),a[0]['self']))
setverts(cloth,best[2]);out={'before':before,'trials':[{'margin_m':a[3],'physical':a[0],'pre':a[1]} for a in trials],'final':best[0],'pre':best[1],'chosen_margin_m':best[3]}
(P/'seated_diagonal_pallu_qa.json').write_text(json.dumps(out,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(P/'Seated_Diagonal_Pallu_REJECT_OR_REVIEW.blend'));print('DIAGONAL_FINAL',out,flush=True)
