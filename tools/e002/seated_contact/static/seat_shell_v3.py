"""Pose-specific connected saree seated drape from the original 241x41 source.
Support-aware continuous section garment corrective, not the failed point projection.
Native source remains unchanged. Static diagnostic.
"""
import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from elder_native_pose import capture,basis_capture,restore,pelvis_sink,lean,spin_world,arm_target,apply_absolute
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];src=bpy.data.objects['Lakshmi continuous woven saree ribbon'];elder_coll=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'));elder=set(elder_coll.all_objects)
F=Vector((-.858,-.514,0)).normalized();U=Vector((0,0,1));L=U.cross(F)
s.frame_set(1);bpy.context.view_layer.update();base=capture(r);basis=basis_capture(r)
for o in s.objects:
 if (o not in elder and o.type not in {'LIGHT','CAMERA'}) or any(x in o.name.lower() for x in ['pitcher','buttermilk','churn']):o.hide_render=True;o.hide_viewport=True
vis={o.name:o.hide_viewport for o in elder}
for o in elder:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update()
origact=r.animation_data.action;origact.use_fake_user=True;r.animation_data.action=None;restore(r,basis)
pelvis_sink(r,.270,base,F,shift=-.18)
# Rest the approved hands on the upper lap with wrist alignment driven by
# the actual forearm, not a forced horizontal pose or stretched bone.
old=capture(r);targets={};wrist_deg={}
for sd in 'lr':
 hip=r.pose.bones[sd+'-thigh'].head;kn=r.pose.bones[sd+'-thigh'].tail
 W=hip.lerp(kn,.56).copy()+U*.145+(L if sd=='l' else -L)*.045
 H=old[sd+'-hand'].copy();H.translation=W
 opts=[]
 for swivel in range(-105,106,5):
  try: M=arm_target(r,sd,old,H,swivel)
  except ValueError:continue
  E=M[sd+'-forearm'].translation;direction=(W-E).normalized()
  wanted=(F-U*.35).normalized()
  score=math.degrees(direction.angle(wanted))+95*(E-old[sd+'-forearm'].translation).length
  opts.append((score,swivel,E,direction))
 if not opts:raise RuntimeError('hand target unreachable')
 _,swiv,E,direction=min(opts,key=lambda x:x[0])
 want=(F-U*.20).normalized();Y=(direction*.78+want*.22).normalized()
 q=old[sd+'-hand'].to_quaternion();oldY=q@Vector((0,1,0));thumb=old[sd+'-finger-1-1'].translation-old[sd+'-hand'].translation;thumb-=oldY*thumb.dot(oldY);thumb.normalize()
 rot=oldY.rotation_difference(Y);nthumb=rot@thumb;wantthumb=(-L if sd=='l' else L);wantthumb-=Y*wantthumb.dot(Y);wantthumb.normalize();roll=math.atan2(Y.dot(nthumb.cross(wantthumb)),nthumb.dot(wantthumb))
 H=(Quaternion(Y,roll)@rot@q).to_matrix().to_4x4();H.translation=W
 M=arm_target(r,sd,old,H,swiv);targets.update(M);wrist_deg[sd]=math.degrees(direction.angle(Y))
apply_absolute(r,targets)
print('REST WRISTS',wrist_deg,flush=True)
for p in r.pose.bones:
 p.rotation_mode='QUATERNION'
 for prop in ('location','rotation_quaternion','scale'):p.keyframe_insert(prop,frame=1,group=p.name)
r.animation_data.action.name='Independent seated static support native pose'
for o in elder:o.hide_viewport=vis[o.name]
for o in s.objects:
 if any(k in o.name.lower() for k in ['pitcher','buttermilk','churn']):
  o.animation_data_clear();o.hide_render=True;o.hide_viewport=True
skin.hide_viewport=False;skin.hide_render=True
r.hide_viewport=False;body.hide_viewport=False;shirt.hide_viewport=False;src.hide_viewport=False
bpy.context.view_layer.update()
assert all((r.pose.bones[sd+'-foot'].head-base[sd+'-foot'].translation).length<.0001 for sd in 'lr')
def ev(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh()
 try:return [e.matrix_world@v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
 finally:e.to_mesh_clear()
def geom(o):
 v,p=ev(o);return v,p,BVHTree.FromPolygons(v,p)
def cube(name,center,dims,mat=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center)
 o=bpy.context.object;o.name=name;o.dimensions=dims;o.rotation_euler.z=math.atan2(F.y,F.x)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if mat:o.data.materials.append(mat)
 return o
P=r.pose.bones['pelvis'].head.copy();C=P-F*.035;D=.156;W=.192
B,_=ev(skin);# select skin vertex indices with majority lower body weights and lower trunk
G=[g.name for g in skin.vertex_groups]
lower=[]
for v in skin.data.vertices:
 w=sum(g.weight for g in v.groups if G[g.group] in ['pelvis','l-thigh','r-thigh','l-shin','r-shin','l-foot','r-foot','spine-4','spine-3','spine-2','spine-1'])
 if w>.42:lower.append(B[v.index])
vset=[v for v in lower if abs((v-C).dot(F))<D and abs((v-C).dot(L))<W and .25<v.z<.60]
assert vset
top=min(v.z for v in vset)-.009;C.z=top-.026
wood=bpy.data.materials.new('Diagnostic true timber');wood.diffuse_color=(.22,.096,.036,1);wood.use_nodes=True;bs=wood.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.22,.096,.036,1);bs.inputs['Roughness'].default_value=.79
seat=cube('Seated drape actual timber support',C,(D*2,W*2,.052),wood)
legs=[]
for dx in (-1,1):
 for dy in (-1,1):
  p=C+F*dx*(D-.040)+L*dy*(W-.04);p.z=(top-.052)/2
  legs.append(cube('Seated drape actual stool leg',p,(.047,.047,top-.052),wood))
mat=bpy.data.materials.new('Review courtyard neutral earthen floor');mat.diffuse_color=(.19,.15,.11,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.19,.15,.11,1);bs.inputs['Roughness'].default_value=.96
floor=cube('Seated drape actual ground',Vector((0,0,min(v.z for v in B)-.026)),(4,4,.05),mat)
print('SEAT',list(P),list(C),top,min(v.z for v in vset),flush=True)
# use same original gold selvedge + exact original quad order, source snapshot at final pose
# turn off subdivision/thickness in copied file to obtain control vertex coordinates;
# pre-collision guide is applied to original source before sampling.
for m in src.modifiers:
 if m.type in {'SUBSURF','SOLIDIFY'}:m.show_viewport=False
bpy.context.view_layer.update();Q,faces=ev(src);assert len(Q)==9881
# use actual body coordinates and support in local planar axes about the hip.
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
def intersect_ray(poly,axis,origin):
 dx,dy=axis;ox,oy=origin;xx=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  x=p[0]-ox;y=p[1]-oy;u=q[0]-p[0];v=q[1]-p[1];det=dx*v-dy*u
  if abs(det)>1e-10:
   t=(x*v-y*u)/det;k=(x*dy-y*dx)/det
   if t>=0 and 0<=k<=1:xx.append(t)
 return max(xx) if xx else .14
def ss(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
from functools import lru_cache
@lru_cache(maxsize=512)
def make_hull(z):
 # collect actual skin coordinates across a wide enough slab to incorporate
 # surface curvature. Include chair surface through its full floor-to-seat path.
 pts=[planar(v) for v in lower if abs(v.z-z)<.035]
 # support-aware continuous cloth sections extend outside timber edge instead
 # of projecting only vertices that already crossed wood. Slight bias toward
 # lower legs/front and smooth rear fabric clearance. 
 if top-.085<z<top+.024:
  # actual finite slab and leg envelope projects the occupied space.
  cc=planar(C)
  for i in (-1,1):
   for j in (-1,1):pts.append((cc[0]+i*D,cc[1]+j*W))
 # Include an interior origin for an unbroken drape even with two separate legs.
 if not pts:pts=[(-.16,-.16),(-.16,.16),(.16,.16),(.16,-.16)]
 # convex outer envelope must include actual surface; allow 10mm fabric standoff 
 # at hip/thigh and 6mm in lower fabric. Use circle margin around every hull corner.
 h=hull(pts);margin=.012+.008*ss(.18,.40,z)
 pts=[(x+margin*math.cos(2*math.pi*j/8),y+margin*math.sin(2*math.pi*j/8))for x,y in h for j in range(8)]
 return hull(pts)
# Compute smooth stack of finite support + body cross sections with original row angles.
# Need retain top waist and front/rear tuck. Use actual waist source angle with polar
# center from median of full top perimeter, never duplicate another character geometry.
toppts=np.array([planar(Q[i*41+40]) for i in range(157)])
center=np.mean(toppts[:145],axis=0);pvals=[];orig=np.array(Q)
# For each row preserve seam and original angular distribution from waist.
for i in range(157):
 oldrow=Q[i*41:(i+1)*41];qtop=oldrow[40];xy=planar(qtop);a=math.atan2(xy[1]-center[1],xy[0]-center[0]);axis=(math.cos(a),math.sin(a))
 # Preserve the actual source waist height and its distribution, shortened hem follows gravity.
 # Use smooth vertical progression; front lap is formed by radial body hull at each height.
 for j in range(41):
  u=j/40.;rear=ss(-.15,.85,-math.cos(a));hem=.065+(top+.008-.065)*rear;z=hem+(qtop.z-hem)*u
  # Use smoothly varying center from feet toward original waist center.
  # Horizontal hull centroid keeps rays well within each cross-section.
  poly=make_hull(round(z/.005)*.005) # cached at z per row not same z for all; cost bounded
  ox=sum(x for x,y in poly)/len(poly);oy=sum(y for x,y in poly)/len(poly)
  # original waist is gently retained at j>=34 to preserve real overlap seam.
  rr=intersect_ray(poly,axis,(ox,oy))
  # restrained longitudinal folds; all add outside, not inside support envelope.
  wave=.0045*(.5+.5*math.cos(2*math.pi*i/8.+.5*math.sin(u*math.pi))) * (1-ss(.72,1.,u))
  q=world(ox+axis[0]*(rr+wave),oy+axis[1]*(rr+wave),z)
  v=0.0
  pvals.append(q)
# Trace original shared waist edge into the upper drape: fade the exact change
# at the row156 cuff across the immediately connected ribbon so no glued panels.
TUCK=list(src['visible_tuck_vertex_indices']);Delta=[pvals[k]-Q[k] for k in TUCK]
BV,_=ev(shirt)
@lru_cache(maxsize=512)
def upper_hull(z):
 pts=[planar(v) for v in lower if abs(v.z-z)<.025 and v.z>.45]+[planar(v)for v in BV if abs(v.z-z)<.025 and (v-P).dot(L)>-.25 and (v-P).dot(L)<.25];return hull(pts) if len(pts)>5 else []
for i in range(157,241):
 for j in range(41):
  q=Q[i*41+j].copy()+Delta[j]*(1-ss(157,172,i))
  if i<211:
   # radial outward surface route on actual torso and blouse, not spot pushing.
   xx,yy=planar(q);poly=upper_hull(round(q.z/.005)*.005)
   if len(poly)>3:
    ox=sum(a for a,b in poly)/len(poly);oy=sum(b for a,b in poly)/len(poly);dx=xx-ox;dy=yy-oy;rad=math.hypot(dx,dy)
    if rad>.001:
     dir=(dx/rad,dy/rad);want=intersect_ray(poly,dir,(ox,oy))+.008
     if want>rad and want-rad<.10:q=world(ox+dir[0]*want,oy+dir[1]*want,q.z)

  # Tail hangs from behind shoulder. Guide full rows around rear seat profile
  # with a smooth rear offset rather than a per-crossing finite slab snap.
  if i>=210:
   dc=(q-C).dot(F);near=1-ss(top+.01,top+.075,q.z);tail=ss(210,224,i);target=-D-.012
   q += F*(min(0,target-dc)*near*tail)
  pvals.append(q)
assert len(pvals)==len(Q)
# Keep cloth original topology/materials. Original source retained hidden.
me=bpy.data.meshes.new('Connected seated saree corrective • exact native quad topology');me.from_pydata(pvals,[],faces);me.update();obj=bpy.data.objects.new('Lakshmi seated saree • support-aware actual corrective',me);elder_coll.objects.link(obj)
for m in src.data.materials:obj.data.materials.append(m)
for p,sp in zip(me.polygons,src.data.polygons):p.material_index=sp.material_index;p.use_smooth=True
src.hide_render=True;src.hide_viewport=True
sub=obj.modifiers.new('Continuous original cloth smoothing','SUBSURF');sub.levels=1;sub.render_levels=1
clear=next(m for m in src.modifiers if m.type=='NODES');ng=obj.modifiers.new('Original verified body clearance','NODES');ng.node_group=clear.node_group
for k in clear.keys():
 try:ng[k]=clear[k]
 except:pass
sol=obj.modifiers.new('Actual cloth 1.8mm thickness','SOLIDIFY');sol.thickness=.0018;sol.offset=0
# independent source collision check
def audit():
 vv,ff,t=geom(obj);_,_,bt=geom(skin);_,_,ht=geom(shirt);_,_,st=geom(seat);lt=[geom(x)[2] for x in legs]
 return {'skin_saree_pairs':len(bt.overlap(t)),'blouse_saree_pairs':len(ht.overlap(t)),'seat_saree_pairs':len(st.overlap(t)),'seat_leg_saree_pairs':sum(len(q.overlap(t))for q in lt),'seat_skin_pairs':len(st.overlap(bt)), 'skin_floor_pairs':len(geom(floor)[2].overlap(bt)),'cloth_floor_pairs':len(geom(floor)[2].overlap(t)),'min_cloth_z':min(v.z for v in vv),'native_leg_fixed_drift_mm':{sd:1000*(r.pose.bones[sd+'-foot'].head-base[sd+'-foot'].translation).length for sd in 'lr'},'wrist_deg':wrist_deg,'max_edge_m':max((vv[a]-vv[b]).length for f in ff for a,b in zip(f,f[1:]+f[:1]))}
bpy.context.view_layer.update();rr=audit();print('STATIC AUDIT',rr,flush=True)
# actual low-res native visuals in three unhidden angles, no cutaway stool.
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.frame_start=1;s.frame_end=1
def camera(angle):
 theta=math.radians(angle);d=(F*math.cos(theta)+L*math.sin(theta));t=P.copy();t.z=.62;t+=F*.08
 cam=s.camera;cam.animation_data_clear();cam.location=t+d*2.70+U*.20;cam.rotation_quaternion=(t-cam.location).to_track_quat('-Z','Y');cam.data.type='PERSP';cam.data.lens=41
camera(28);s.frame_set(1)
(HERE/'seat_shell_v3_qa.json').write_text(json.dumps({'support_top':top,'seat_center':list(C),'audit':rr,'method':'Connected original quad cloth posed on conservative cross-sectional body and actual stool envelope. Retains source material indices and upper drape. Static not animation.'},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Native_Seat_Shell_V3.blend'),compress=True)
for a,n in [(28,'threequarter'),(86,'side'),(155,'rear')]:
 camera(a);s.render.filepath=str(HERE/f'seat_shell_v3_{n}.png');bpy.ops.render.render(write_still=True)
