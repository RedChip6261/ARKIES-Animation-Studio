"""Coherent seated lower-wrap reconstruction on actual leg/seat section envelope.
Keep exact original 241x41 connected topology, gold material IDs, and gravity-settled hem reference.
No new character or story content."""
import bpy,numpy as np,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from scipy import sparse
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter1d,gaussian_filter,maximum_filter1d
P=Path(__file__).resolve().parent;src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update()
r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));body=bpy.data.objects['Lakshmi unique elderly female body'];shirt=bpy.data.objects['Lakshmi connected fitted blouse'];cloth=next(o for o in s.objects if o.name.startswith('Seated dedicated fabric'));frozen=next(o for o in s.objects if o.name.startswith('Seated cotton'));raw=bpy.data.objects['Lakshmi continuous woven saree ribbon'];seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
def digest(o):
 v=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',v.ravel());return hashlib.sha256(v.tobytes()).hexdigest()
identity=json.loads((P/'latest_identity_reference.json').read_text());same={'body':digest(body)==identity['body_basis_sha256'],'skin':digest(skin)==identity['skin_basis_sha256']};assert all(same.values()),same
# Preserve all seated limb matrices, anchor the disconnected head joint and retain current local rotation.
prev={b.name:b.matrix_basis.copy()for b in r.pose.bones};gap_before=(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length*1000
act=r.animation_data.action;act.use_fake_user=True;r.animation_data.action=None
for b in r.pose.bones:b.matrix_basis=prev[b.name]
r.pose.bones['head'].location=(0,0,0);bpy.context.view_layer.update()
# neutral attentive gaze, no fabricated dialogue.
r.animation_data.action=bpy.data.actions.new('Coherent seated diagnostic native pose')
for b in r.pose.bones:
 b.rotation_mode='QUATERNION'
 for k in ('location','rotation_quaternion','scale'):b.keyframe_insert(k,frame=32,group=b.name)
print('IDENTITY_RAW_SAME',same,'HEAD_GAP',gap_before,(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length*1000,flush=True)
F=np.array([-.858,-.514,0.]);F/=np.linalg.norm(F);L=np.cross([0,0,1],F);P0=np.array(r.pose.bones['pelvis'].head)
def xy(v):return np.c_[(v-P0)@F,(v-P0)@L]
def world(a,z):return P0[:2]+a[0]*F[:2]+a[1]*L[:2]
skin.hide_viewport=False;cloth.hide_viewport=False;raw.hide_viewport=False;bpy.context.view_layer.update()
sv,sf,*_=evaluated(skin);base,bf,*_=evaluated(cloth,-1);rv,rf,*_=evaluated(raw,0);assert len(base)==len(rv)==9881
Q=base.reshape(241,41,3);R=rv.reshape(241,41,3)
# Use actual last shared waistband rest angles: monotonic original wrap travels one full turn and an overlap.
top=R[:157,40];o=xy(top).mean(0);a=np.unwrap(np.arctan2(xy(top)[:,1]-o[1],xy(top)[:,0]-o[0]));assert np.all(np.diff(a)>0)
angles=a.copy()
# Smooth actual gravitation-settled hem, preserve rear seat-rise and front lower fall.
hem=gaussian_filter1d(Q[:157,0,2],2.5,mode='nearest');topz=gaussian_filter1d(top[:,2],1.5,mode='nearest')
stv,stf,*_=evaluated(seat);top_seat=float(stv[:,2].max());seatxy=xy(stv);seatpoly=seatxy[ConvexHull(seatxy).vertices]
rear=np.clip((-np.cos(angles)-.15)/.65,0,1);rear=rear*rear*(3-2*rear);hem=np.maximum(hem,.095+(top_seat+.004-.095)*rear)
# Normalize repeated-wrap hem to periodic original gravity route.
for i,th in enumerate(angles):
 if th>angles[0]+2*np.pi:
  ref=np.interp(th-2*np.pi,angles,hem);hem[i]=max(hem[i],ref+.004)
# lower actual skin excluding arms/hands. Actual triangles intersect horizontal sections.
names={g.index:g.name for g in skin.vertex_groups}
arm=np.array([sum(w.weight for w in v.groups if any(t in names[w.group]for t in ('upper_arm','forearm','hand','finger')))>.2 for v in skin.data.vertices])
sf2=sf[~np.any(arm[sf],axis=1)]
# Body sections are generated using actual triangle-plane intersections, margin via rays.
tri=sv[sf2];zs=np.linspace(.075,.690,124);theta=np.linspace(-math.pi,math.pi,721);dirs=np.c_[np.cos(theta),np.sin(theta)]
section_cent=[];hulls=[]
def hull_at(z):
 hit=tri[(tri[:,:,2].min(1)<=z)&(tri[:,:,2].max(1)>=z)]
 pts=[]
 for i,j in [(0,1),(1,2),(2,0)]:
  u=hit[:,i];v=hit[:,j];m=((u[:,2]-z)*(v[:,2]-z)<=0)&(np.abs(v[:,2]-u[:,2])>1e-7)
  aa=u[m];bb=v[m];t=(z-aa[:,2])/(bb[:,2]-aa[:,2]);pts.append(xy(aa+(bb-aa)*t[:,None]))
 points=np.concatenate(pts,axis=0)
 if len(points)<4:points=xy(sv[(~arm)&(np.abs(sv[:,2]-z)<.025)])
 if len(points)<3:return None
 return points[ConvexHull(points).vertices]
last=None
for z in zs:
 h=hull_at(z)
 if h is None:h=last
 assert h is not None;last=h;hulls.append(h);section_cent.append(h.mean(0))
cent=gaussian_filter1d(np.array(section_cent),2.0,axis=0,mode='nearest')
def radial(poly,origin):
 # A convex polygon is half-space bounded. Ray exit is minimum positive edge-plane intersection.
 H=ConvexHull(poly);A=H.equations[:,:2];c=H.equations[:,2];num=-(A@origin+c);de=A@dirs.T
 rat=np.divide(num[:,None],de,out=np.full_like(de,np.inf),where=de>1e-7)
 return np.maximum(np.min(rat,axis=0),.001)
rbody=[]
for z,h,c in zip(zs,hulls,cent):
 if np.max(ConvexHull(h).equations[:,:2]@c+ConvexHull(h).equations[:,2])>0:c[:]=h.mean(0)
 rr=radial(h,c)
 # Actual support included only around the slab and only when lower cloth crosses its height.
 if top_seat-.058<z<top_seat+.002:
  # convex union of actual body section and support, smoothly taper before/after slab.
  hh=np.vstack([h,seatpoly]);rr2=radial(hh,c);rr=np.maximum(rr,rr2)
 rbody.append(rr)
rbody=np.array(rbody);smoothed=gaussian_filter(rbody,[1.0,2.0],mode=('nearest','wrap'));rbody=np.maximum(rbody,smoothed)
# Smooth support transitions over adjacent section bands without penetrating the slab.
rbody=maximum_filter1d(rbody,size=3,axis=0,mode='nearest')
def radius(z,t):
 zi=np.interp(z,zs,np.arange(len(zs)));i=int(np.clip(zi,0,len(zs)-2));u=np.clip(zi-i,0,1);tt=(t+np.pi)%(2*np.pi)-np.pi
 x=np.interp(tt,theta,rbody[i]);y=np.interp(tt,theta,rbody[i+1])
 return (1-u)*x+u*y,(1-u)*cent[i]+u*cent[i+1]
# Derive gentle positive physical fold slack. Original physically settled hem and wrap silhouette guide the reconstruction;
# strictly monotonic circumferential/vertical chart and explicit layer separation prevent folded triangles.
V=base.copy();lower=V[:157*41].reshape(157,41,3)
for i,th in enumerate(angles):
 outer=np.clip((th-(angles[0]+2*np.pi-.20))/.20,0,1);outer=outer*outer*(3-2*outer)
 for j in range(41):
  t=j/40.;z=(1-t)*hem[i]+t*topz[i];rr,c=radius(z,th)
  # Periodic drape pleats: radial positive 3mm fold, largest near hem, vanishing at waistband.
  pleat=.0035*(.5+.5*math.cos(13*th+.7*math.sin(4*z)))*(1-t)**.60
  slack=.006+.002*(1-t)+pleat+.010*outer
  q2=c+(rr+slack)*np.array([math.cos(th),math.sin(th)])
  lower[i,j,:2]=world(q2,z);lower[i,j,2]=z
# Reattach upper strip along 40 actual shared edges (not pasted).
tuck=list(raw['visible_tuck_vertex_indices']);D=V[tuck]-R.reshape(-1,3)[tuck]
for i in range(157,241):
 for j in range(41):
  k=i*41+j;u=np.clip((i-157)/22,0,1);u=u*u*(3-2*u)
  # Preserve the actual physically-settled tail reference, not the failed point-clamped frozen mesh.
  f=np.clip((i-211)/19,0,1);f=f*f*(3-2*f)
  V[k]=(rv[k]+D[j]*(1-u))*(1-f)+base[k]*f
# Evaluate raw lower section without upper strip. No render until whole candidate passes.
def stats(v,f):
 b=bvh(v,f);p=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);p=p[p[:,0]<p[:,1]];x=f[p[:,0]];y=f[p[:,1]];p=p[~np.any(x[:,:,None]==y[:,None,:],axis=(1,2))]
 return {'skin':len(b.overlap(bvh(sv,sf))),'seat':len(b.overlap(bvh(*evaluated(seat)[:2]))),'legs':sum(len(b.overlap(bvh(*evaluated(x)[:2])))for x in legs),'floor':len(b.overlap(bvh(*evaluated(floor)[:2]))),'self':len(p)}
lf=bf[np.all(bf<157*41,axis=1)]
print('LOWER_RAW_BEFORE',stats(base,lf),flush=True);print('LOWER_RAW_AFTER',stats(V,lf),flush=True);print('FULL_RAW_AFTER',stats(V,bf),flush=True)
# Retain exact original topology, materials and connected seam, with physical thickness only later.
data=cloth.data.copy();obj=bpy.data.objects.new('Seated coherent continuous garment control surface',data);s.collection.objects.link(obj);obj.matrix_world=cloth.matrix_world.copy();mm=np.array(obj.matrix_world,dtype=float);local=(V-mm[:3,3])@np.linalg.inv(mm[:3,:3]).T;data.vertices.foreach_set('co',local.astype(np.float32).ravel());data.update()
cloth.hide_render=True;cloth.hide_viewport=True;frozen.hide_render=True;frozen.hide_viewport=True;raw.hide_render=True;raw.hide_viewport=True
sub=obj.modifiers.new('Continuous source cloth subdivision','SUBSURF');sub.levels=1;sub.render_levels=1
# Mark actual source row for upper/lower analysis carried through subdivision.
a=obj.data.attributes.new(name='source continuous row',type='FLOAT',domain='POINT');a.data.foreach_set('value',np.repeat(np.arange(241,dtype=np.float32),41))
bpy.context.view_layer.update();s.frame_set(32);bpy.ops.wm.save_as_mainfile(filepath=str(P/'Seated_Coherent_Lower_Construction_REVIEW.blend'))
(P/'seated_lower_initial_stats.json').write_text(json.dumps({'identity_basis':same,'head_gap_mm':(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length*1000,'lower_raw_before':stats(base,lf),'lower_raw_after':stats(V,lf),'full_raw_after':stats(V,bf),'seat_top':top_seat},indent=2))
