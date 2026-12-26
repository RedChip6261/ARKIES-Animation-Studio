"""Dedicated static seated saree geometry; independent of standing rest shell.
Direct new concentric cut sections around actual posed leg/torso geometry, with
native connected waist tuck, actual support-aware hem and traditional border.
The source standing mesh and all actor data remain original in the copied file.
"""
import bpy,math,sys,json,numpy as np
from pathlib import Path
from functools import lru_cache
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(1);r=bpy.data.objects['Lakshmi armature'];skin=next(x for x in s.objects if x.name.startswith('Lakshmi master collision reference'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];reference=bpy.data.objects['Lakshmi continuous woven saree ribbon'];old_shell=next(x for x in s.objects if x.name.startswith('Lakshmi seated saree'));seat=bpy.data.objects['Seated drape actual timber support'];legs=[x for x in s.objects if x.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground'];coll=reference.users_collection[0]
F=Vector((-.858,-.514,0)).normalized();U=Vector((0,0,1));L=U.cross(F);P=r.pose.bones['pelvis'].head.copy()
for o in s.objects:
 if any(k in o.name.lower() for k in ['pitcher','buttermilk','churn']):o.animation_data_clear();o.hide_render=True;o.hide_viewport=True
def ev(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(f.vertices)for f in m.polygons],[f.material_index for f in m.polygons]
 finally:e.to_mesh_clear()
def tr(o):
 v,p,_=ev(o);return BVHTree.FromPolygons(v,p)
def planar(v):return ((v-P).dot(F),(v-P).dot(L))
def world(x,y,z):q=P+F*x+L*y;q.z=z;return q
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hull(points):
 p=sorted(set((round(x,5),round(y,5))for x,y in points));a=[];b=[]
 for x in p:
  while len(a)>=2 and cross(a[-2],a[-1],x)<=0:a.pop()
  a.append(x)
 for x in reversed(p):
  while len(b)>=2 and cross(b[-2],b[-1],x)<=0:b.pop()
  b.append(x)
 return a[:-1]+b[:-1]
def ray(poly,axis,origin):
 dx,dy=axis;ox,oy=origin;xx=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  x=p[0]-ox;y=p[1]-oy;u=q[0]-p[0];v=q[1]-p[1];det=dx*v-dy*u
  if abs(det)>1e-10:
   t=(x*v-y*u)/det;k=(x*dy-y*dx)/det
   if t>=0 and 0<=k<=1:xx.append(t)
 return max(xx) if xx else .15
def ss(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
# Read real original upper drape only as style/shape reference; lower shell is new.
reference.hide_viewport=False;reference.hide_render=True
for m in reference.modifiers:
 if m.type in {'SUBSURF','SOLIDIFY'}:m.show_viewport=False
bpy.context.view_layer.update();Q,faces,materials=ev(reference);assert len(Q)==9881
B,_,_=ev(skin);S,_,_=ev(shirt);top=max(v.z for v in ev(seat)[0]);allobs=[ev(seat)[0]]+[ev(o)[0]for o in legs]
groups=[g.name for g in skin.vertex_groups]
# Retain every posed leg, hip and torso vertex including mixed weighting at
# anatomical joins; exclude only vertices clearly in arm/head groups.
bodypts=[]
for v in skin.data.vertices:
 bad=sum(g.weight for g in v.groups if any(x in groups[g.group] for x in ['-upper_arm','-forearm','-hand','-finger','head','neck']))
 if bad<.40:bodypts.append(B[v.index])
bodyxyz=np.array([(a,b,v.z)for v in bodypts for a,b in [planar(v)]])
obxyz=[]
for vv in allobs:
 ar=np.array([(a,b,v.z)for v in vv for a,b in [planar(v)]])
 obxyz.append(ar)
# Fresh measured concentric pattern: every normal front/side band uses a
# COMMON height, unlike the rejected inherited diagonal waist sampling.
# Include actual support slab only where its finite z range intersects.
# Use expanded slice envelope to guarantee between-ring body coverage.
@lru_cache(maxsize=512)
def section(z):
 a=bodyxyz[np.abs(bodyxyz[:,2]-z)<.047];pts=[tuple(x[:2])for x in a]
 for arr in obxyz:
  if arr[:,2].min()-.014<z<arr[:,2].max()+.014:pts.extend(map(tuple,arr[:,:2]))
 if len(pts)<4:pts=[(-.14,-.14),(-.14,.14),(.14,.14),(.14,-.14)]
 h=hull(pts);M=.014+.003*ss(.22,.42,z);h=hull([(x+M*math.cos(2*math.pi*j/16),y+M*math.sin(2*math.pi*j/16))for x,y in h for j in range(16)])
 return h,(sum(x for x,y in h)/len(h),sum(y for x,y in h)/len(h))
waist=np.array([planar(Q[i*41+40])for i in range(157)]);ctr=waist[:145].mean(axis=0);angles=np.unwrap(np.arctan2(waist[:,1]-ctr[1],waist[:,0]-ctr[0]))
# Smooth angle spacing with a measured source start and full overlap, removing
# irregular inherited rest widths while retaining same wrapped direction/tuck.
angs=np.linspace(angles[0],angles[0]+(angles[-1]-angles[0]),157)
zwa=float(np.median([Q[i*41+40].z for i in range(157)]));pvals=[]
print('DEDICATED','waist',zwa,'theta span',angs[-1]-angs[0],'support',top,flush=True)
for i,a in enumerate(angs):
 axis=(math.cos(a),math.sin(a))
 # Back-only shortened hem rests on seat beyond rear edge, all lateral/front
 # lengths same so no spurious bare thigh/knee. 
 rear=ss(.88,.995,-math.cos(a));hem=.066+(top+.010-.066)*rear
 for j in range(41):
  u=j/40.;z=hem+(zwa-hem)*u
  # Slight top waist shape variation follows actual torso source only over last band
  z+=(Q[i*41+40].z-zwa)*ss(.88,1,u)
  poly,center=section(round(z/.004)*.004);rad=ray(poly,axis,center)
  # Real cloth fold ridge added outside envelope, narrow front pleats and subdued side folds.
  front=.4+.6*ss(-.2,.7,math.cos(a));wave=(.002+.006*front)*(0.5+0.5*math.cos(i*.9+u*.8))*(1-.7*ss(.82,1,u))
  q=world(center[0]+axis[0]*(rad+wave),center[1]+axis[1]*(rad+wave),z)
  pvals.append(q)
# Weld real 40 shared waist edges directly to shoulder strip. The upper strip
# receives seam displacement with smooth lengthwise relaxation, not a pasted
# independent front panel. Source material layering is kept.
tuck=list(reference['visible_tuck_vertex_indices']);delta=[pvals[k]-Q[k]for k in tuck]
# New upper strip positions follow old shoulder path; whole-row normal clearance
# distributed across width, with restrained motion to prevent sharp point spikes.
rows=[]
for i in range(157,241):
 row=[]
 for j in range(41):
  q=Q[i*41+j].copy()+delta[j]*(1-ss(157,171,i))
  if i>=214:
   C=seat.location;D=.156;dc=(q-C).dot(F);fac=ss(214,227,i)*(1-ss(top+.015,top+.080,q.z));q+=F*min(0,-D-.014-dc)*fac
  row.append(q)
 rows.append(row)
bt=tr(shirt);sk=tr(skin);rowpush=[]
for k,row in enumerate(rows):
 center=row[20];a=rows[max(0,k-1)][20];b=rows[min(len(rows)-1,k+1)][20]
 normal=(row[-1]-row[0]).cross(b-a)
 if normal.length>1e-8:normal.normalize()
 else:normal=U.copy()
 # Pallu front/back should be outward from torso; top shoulder outward up.
 radial=center-P;radial.z*=.20
 if normal.dot(radial)<0:normal=-normal
 x=0
 for q in row:
  for T in [bt,sk]:
   hit,n,_,d=T.find_nearest(q)
   if d<.022 and n.dot(normal)>.30:
    signed=(q-hit).dot(n)
    if signed<.006:x=max(x,min(.018,(.006-signed)/max(.30,n.dot(normal))))
 rowpush.append((normal,x*ss(0,9,k)))
# apply smooth broad pattern strip correction, not independent point clamps.
for k,row in enumerate(rows):
 x=max(rowpush[k][1],.55*rowpush[max(0,k-1)][1],.55*rowpush[min(len(rows)-1,k+1)][1]);n=rowpush[k][0]
 pvals.extend([q+n*x for q in row])
assert len(pvals)==len(Q)
me=bpy.data.meshes.new('Dedicated seated cloth pattern • actual continuous topology');me.from_pydata(pvals,[],faces);me.update();out=bpy.data.objects.new('Dedicated seated saree • new static garment geometry',me);coll.objects.link(out)
for m in reference.data.materials:me.materials.append(m)
for q,i in zip(me.polygons,materials):q.material_index=i;q.use_smooth=True
old_shell.hide_viewport=True;old_shell.hide_render=True;reference.hide_viewport=True;reference.hide_render=True
sub=out.modifiers.new('Soft direct seated fabric surface','SUBSURF');sub.levels=1;sub.render_levels=1
sol=out.modifiers.new('Genuine thin woven border thickness','SOLIDIFY');sol.thickness=.0018;sol.offset=0
bpy.context.view_layer.update();t=tr(out);counts={'skin':len(t.overlap(sk)),'blouse':len(t.overlap(bt)),'seat':len(t.overlap(tr(seat))),'legs':sum(len(t.overlap(tr(o)))for o in legs),'floor':len(t.overlap(tr(floor))), 'seat_skin':len(tr(seat).overlap(sk))}
print('DEDICATED QA',counts,flush=True);(HERE/'dedicated_seat_qa.json').write_text(json.dumps({'actual_pairs':counts,'design':'New measured common-height seated fabric sections; exact 40 waist seam edges, original materials, separate unchanged source; rear-only shortened hem; no cloth sim'},indent=2)+'\n')
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=6;s.cycles.use_denoising=False;s.frame_start=1;s.frame_end=1
def cam(a):
 d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=P.copy();t.z=.63;t+=F*.08;c=s.camera;c.animation_data_clear();c.location=t+d*2.6+U*.2;c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40
cam(28);bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Dedicated_Seated_Saree_Static.blend'),compress=True)
for a,n in [(28,'threequarter'),(86,'side'),(155,'rear')]:
 cam(a);s.render.filepath=str(HERE/f'dedicated_seated_{n}.png');bpy.ops.render.render(write_still=True)
