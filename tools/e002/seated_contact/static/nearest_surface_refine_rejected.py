"""Refine seated shell with actual native hand poses and simultaneous signed
surface constraints on dense evaluated cotton. Isolated static proof only.
The real cloth support route is authored in seat_shell.py; corrections are
small local body/garment/leg clearances, not another seat projection."""
import bpy,sys,math,json,collections,time,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
from elder_native_pose import capture,arm_target,apply_absolute,arm_aim
s=bpy.context.scene;s.frame_set(1);r=bpy.data.objects['Lakshmi armature'];skin=next(x for x in s.objects if x.name.startswith('Lakshmi master collision reference'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];obj=next(x for x in s.objects if x.name.startswith('Lakshmi seated saree'));seat=bpy.data.objects['Seated drape actual timber support'];legs=[x for x in s.objects if x.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
F=Vector((-.858,-.514,0)).normalized();U=Vector((0,0,1));L=U.cross(F)
for o in s.objects:
 if any(x in o.name.lower() for x in ['pitcher','buttermilk','churn']):
  o.animation_data_clear();o.hide_render=True;o.hide_viewport=True
bpy.context.view_layer.update()
orig=capture(r);targets={};angles={}
# Rest both real approved hands over upper thighs, thumbs naturally inward,
# fingertips following relaxed curve. Two-bone IK maintains exact lengths.
for sd in 'lr':
 hip=r.pose.bones[sd+'-thigh'].head;kn=r.pose.bones[sd+'-thigh'].tail
 W=hip.lerp(kn,.42).copy()+U*.125-F*.016+(L if sd=='l' else -L)*.012
 Y=(F-U*.08).normalized();old=orig[sd+'-hand'];q=old.to_quaternion();oldY=q@Vector((0,1,0))
 thumb=orig[sd+'-finger-1-1'].translation-old.translation;thumb-=oldY*thumb.dot(oldY)
 if thumb.length<1e-7:thumb=q@Vector((1,0,0))
 thumb.normalize();align=oldY.rotation_difference(Y);nthumb=align@thumb;want=(-L if sd=='l' else L);want-=Y*want.dot(Y);want.normalize()
 ang=math.atan2(Y.dot(nthumb.cross(want)),nthumb.dot(want));Q=Quaternion(Y,ang)@align@q
 H=Q.to_matrix().to_4x4();H.translation=W
 options=[]
 for swivel in range(-100,101,5):
  try:
   a=arm_target(r,sd,orig,H,swivel)
  except ValueError:continue
  E=a[sd+'-forearm'].translation
  bend=math.degrees((W-E).angle(Y))
  # natural elbow near body side, avoid too much elbow twist from guide
  score=bend+85*(E-orig[sd+'-forearm'].translation).length+max(0,(E-P).dot(F)) if False else bend+85*(E-orig[sd+'-forearm'].translation).length
  options.append((score,bend,swivel,a))
 if not options:raise RuntimeError('unreachable wrist')
 v=min(options,key=lambda z:z[0]);targets.update(v[-1]);angles[sd]={'wrist_deg':v[1],'swivel_deg':v[2],'target':list(W)}
apply_absolute(r,targets)
for p in r.pose.bones:
 for prop in ('location','rotation_quaternion','scale'):p.keyframe_insert(prop,frame=1,group=p.name)
bpy.context.view_layer.update()
def mesh(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@x.co for x in m.vertices],[tuple(f.vertices)for f in m.polygons],[p.material_index for p in m.polygons]
 finally:e.to_mesh_clear()
def tree(v,p):return BVHTree.FromPolygons(v,p)
sv,sp,_=mesh(skin);st=tree(sv,sp);bv,bp,_=mesh(shirt);bt=tree(bv,bp);tv,tp,_=mesh(seat);tt=tree(tv,tp);lt=[]
for x in legs:
 a,b,_=mesh(x);lt.append(tree(a,b))
# Evaluate dense original corrected shell midsurface, retaining exact materials.
for m in obj.modifiers:
 if m.type=='SOLIDIFY':m.show_viewport=False
bpy.context.view_layer.update();v,p,midx=mesh(obj);print('DENSE',len(v),len(p),'ARMS',angles,flush=True)
N=len(v);adj=[set()for _ in v]
for f in p:
 for a,b in zip(f,f[1:]+f[:1]):adj[a].add(b);adj[b].add(a)
V=np.array(v,dtype=np.float64);origV=V.copy()
# signed closest surface: outward normal against full skin; outer shirt face
# aligned to underlying skin normal so overlapping fabric moves outward.
def push(q,T,margin,shirt_surface=False):
 hit,n,idx,d=T.find_nearest(Vector(q))
 if hit is None:return np.zeros(3)
 if shirt_surface:
  h,nn,_,_=st.find_nearest(hit)
  if nn is not None and n.dot(nn)<0:n=-n
 signed=(Vector(q)-hit).dot(n)
 # Avoid applying to far points unless proven intersecting face.
 if d>.065:return np.zeros(3)
 if signed>=margin:return np.zeros(3)
 delta=np.array(n)*(margin-signed)
 if np.linalg.norm(delta)>.016:delta=delta/np.linalg.norm(delta)*.016
 return delta
stats=[]
for k in range(12):
 t=tree([Vector(q)for q in V],p)
 ov=[t.overlap(q)for q in [st,bt,tt,*lt]];cnt=[len(x)for x in ov];print('ITER',k,cnt,flush=True);stats.append(cnt)
 if all(x==0 for x in cnt) and k>=2:break
 field=np.zeros_like(V);stiff=np.zeros(N,dtype=bool)
 for col,qq in enumerate([st,bt,tt,*lt]):
  ids={j for f,_ in ov[col] for j in p[f]}
  # Include near adjacency of truly intersecting faces to clear triangle spanning.
  near=ids.copy()
  for a in ids:near.update(adj[a])
  margin=(.0042 if col==0 else .0035) if col<2 else .0038
  for i in near:
   d=push(V[i],qq,margin,shirt_surface=col==1)
   if np.linalg.norm(d)>1e-8:
    field[i]+=d;stiff[i]=True
 # Smooth local displacement over actual mesh edges. Keep strict constraints
 # dominant but feather into nearby cotton for natural fold continuation.
 area=set(np.flatnonzero(stiff).tolist())
 for i in list(area):area.update(adj[i])
 for i in list(area):area.update(adj[i])
 for _ in range(2):
  old=field.copy()
  for i in area:
   if adj[i]:
    avg=old[list(adj[i])].mean(axis=0);field[i]=old[i]*(.83 if stiff[i] else .4)+avg*(.17 if stiff[i] else .6)
 norms=np.linalg.norm(field,axis=1);scale=np.minimum(1,.013/np.maximum(norms,1e-8));V+=field*scale[:,None]
# create static dense cloth; preserve original node mesh hidden in copied file.
me=bpy.data.meshes.new('Native support-aware dense seated corrective');me.from_pydata(V.tolist(),[],p);me.update();out=bpy.data.objects.new('Lakshmi seated saree • final static support corrective',me);obj.users_collection[0].objects.link(out)
for m in obj.data.materials:me.materials.append(m)
for f,i in zip(me.polygons,midx):f.material_index=i;f.use_smooth=True
obj.hide_viewport=True;obj.hide_render=True
sol=out.modifiers.new('Actual fine fabric thickness','SOLIDIFY');sol.thickness=.0018;sol.offset=0
bpy.context.view_layer.update()
vv,ff,_=mesh(out);t=tree(vv,ff)
disp=np.linalg.norm(V-origV,axis=1)
qa={'actual_skin_pairs':len(t.overlap(st)),'actual_blouse_pairs':len(t.overlap(bt)),'actual_seat_pairs':len(t.overlap(tt)),'actual_leg_pairs':sum(len(t.overlap(q)) for q in lt),'actual_seat_skin':len(tt.overlap(st)),'actual_floor_skin':len(tree(*mesh(floor)[:2]).overlap(st)),'actual_floor_cloth':len(tree(*mesh(floor)[:2]).overlap(t)),'local_max_mm':float(disp.max()*1000),'local_mean_mm':float(disp.mean()*1000),'wrist':angles,'iteration_midsurface_pairs':stats}
print('FINAL QA',qa,flush=True);(HERE/'seat_static_refine_qa.json').write_text(json.dumps(qa,indent=2)+'\n')
# actual static source + full diagnostic camera framing; no scene props
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.frame_start=1;s.frame_end=1
P=r.pose.bones['pelvis'].head.copy()
def cam(a):
 d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=P.copy();t.z=.63;t+=F*.08;c=s.camera;c.animation_data_clear();c.location=t+d*2.6+U*.2;c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40
cam(28);bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Native_Seat_Static_Refined.blend'),compress=True)
for a,n in [(28,'threequarter'),(86,'side'),(155,'rear')]:
 cam(a);s.render.filepath=str(HERE/f'seat_static_refine_{n}.png');bpy.ops.render.render(write_still=True)
