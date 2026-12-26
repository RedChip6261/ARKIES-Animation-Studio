"""Isolated seated cloth prototype, exact approved native actor, native Blender cloth.
No changes to approved body topology, hands, ornament objects, or standing source .blend."""
import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from elder_native_pose import capture,basis_capture,restore,arm_aim,apply_absolute,pelvis_sink,spin_world,lean
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];shirt=bpy.data.objects['Lakshmi connected fitted blouse']
F=Vector((-.858,-.514,0)).normalized();U=Vector((0,0,1));L=U.cross(F)
# Keep exact source actors in an isolated review file. Only diagnostic stage visible.
s.frame_set(1);bpy.context.view_layer.update()
elder_coll=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
elder=set(elder_coll.all_objects)
for o in s.objects:
 if o not in elder and o.type not in {'LIGHT','CAMERA'}:o.hide_render=True;o.hide_viewport=True
# Original skin reference is hidden in render but enabled in dependency graph.
skin.hide_viewport=False;skin.hide_render=True
for x in [r,body,cloth,shirt]:x.hide_viewport=False;x.hide_render=False
base=capture(r);basis=basis_capture(r)
origact=r.animation_data.action;origact.use_fake_user=True
r.animation_data.action=None
restore(r,basis)
# Keep native leg transforms with original link lengths; use actual planted feet.
# shift backwards by 12cm before sitting to allow knees to project forward.
def ss(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def do_pose(f):
 restore(r,basis);u=ss(24,70,f)
 # knee flex and feet planted as pelvis descends.
 pelvis_sink(r,.270*u,base,F,shift=-.125*u)
 # Lean slightly into seat before settle; hips move back deliberately.
 lean(r,7*math.sin(math.pi*u),F)
 # preserve approved hand shape and use genuine lower arm rotation with fixed lengths.
 # The original neutral arms are naturally bent. Shift both wrists toward lap
 # by rotating forearm, not by changing geometry/bone length.
 for sd in 'lr':
  angle=math.radians((6 if sd=='l' else -2)*u)
  spin_world(r,sd+'-upper_arm',L,angle)
  spin_world(r,sd+'-forearm',L,math.radians(-4*u))
 for p in r.pose.bones:
  p.rotation_mode='QUATERNION'
  # key actual matrix_basis decomposition; no new bone/weight modifications.
  for prop in ('location','rotation_quaternion','scale'):p.keyframe_insert(prop,frame=f,group=p.name)
 for sd in 'lr':
  assert (r.pose.bones[sd+'-foot'].head-base[sd+'-foot'].translation).length<.0001
r.animation_data.action=bpy.data.actions.new('Independent seated support native action')
vis={o.name:o.hide_viewport for o in elder}
for o in elder:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update()
print('POSE AUTHOR BEGIN',flush=True)
for f in range(1,97):
 s.frame_set(f);do_pose(f)
 if f%24==0:print('POSE',f,flush=True)
for o in elder:o.hide_viewport=vis[o.name]
bpy.context.view_layer.update()
# Fit support height against actual seated skin, not guessed proportions.
def ev(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh()
 try:return [e.matrix_world@v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
 finally:e.to_mesh_clear()
def geom(o):
 v,p=ev(o);return v,p,BVHTree.FromPolygons(v,p)
def cube(name,center,dims,mat=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center)
 o=bpy.context.object;o.name=name;o.dimensions=dims
 # orient along F/L (local x forward).
 o.rotation_euler.z=math.atan2(F.y,F.x)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if mat:o.data.materials.append(mat)
 return o
s.frame_set(96);bpy.context.view_layer.update()
P=r.pose.bones['pelvis'].head.copy()
# chair directly underneath rear hip (positive depth forward).
C=P-F*.04;D=.160;W=.194
B,_=ev(skin);vset=[v for v in B if abs((v-C).dot(F))<D and abs((v-C).dot(L))<W and .25<v.z<.60]
assert vset
top=min(v.z for v in vset)-.009
C.z=top-.026
wood=bpy.data.materials.new('Diagnostic true timber');wood.diffuse_color=(.22,.096,.036,1);wood.use_nodes=True;bs=wood.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.22,.096,.036,1);bs.inputs['Roughness'].default_value=.79
seat=cube('Seated drape actual timber support',C,(D*2,W*2,.052),wood)
for dx in (-1,1):
 for dy in (-1,1):
  p=C+F*dx*(D-.040)+L*dy*(W-.04);p.z=(top-.052)/2
  leg=cube('Seated drape actual stool leg',p,(.047,.047,top-.052),wood)
mat=bpy.data.materials.new('Review courtyard neutral earthen floor');mat.diffuse_color=(.19,.15,.11,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.19,.15,.11,1);bs.inputs['Roughness'].default_value=.96
floor=cube('Seated drape actual ground',Vector((0,0,-.025)),(4,4,.05),mat)
print('SEAT',list(P),list(C),top,'body min',min(v.z for v in vset),flush=True)
# New native cloth proxy samples exact original continuous topology, including all
# gold edge columns and the actual shared side tuck at original row 156.
s.frame_set(1);bpy.context.view_layer.update()
N=41;rows=list(sorted(set(range(0,241,2))|{155,156,157,158,239,240}));cols=list(sorted(set(range(0,41,2))|{1,3,37,39,40}))
source=cloth
keep=[i*N+j for i in rows for j in cols];nu=len(cols);nv=len(rows)
keys=source.data.shape_keys.key_blocks;basekey=keys['Basis'];shape=keys[1];wshape=shape.value
verts=[basekey.data[k].co+(shape.data[k].co-basekey.data[k].co)*wshape for k in keep]
faces=[];mids=[]
pmap={tuple(p.vertices):p.material_index for p in source.data.polygons}
for i in range(nv-1):
 for j in range(nu-1):
  faces.append((i*nu+j,(i+1)*nu+j,(i+1)*nu+j+1,i*nu+j+1))
  k=rows[i]*N+cols[j];mids.append(pmap.get((k,k+N,k+N+1,k+1),0))
me=bpy.data.meshes.new('Original continuous gold saree • cloth solver grid');me.from_pydata(verts,[],faces);me.update()
obj=bpy.data.objects.new('Native seated saree • continuous cloth simulation',me);elder_coll.objects.link(obj)
for m in source.data.materials:me.materials.append(m)
for p,i in zip(me.polygons,mids):p.material_index=i;p.use_smooth=True
for g in source.vertex_groups:obj.vertex_groups.new(name=g.name)
for vi,k in enumerate(keep):
 for g in source.data.vertices[k].groups:obj.vertex_groups[g.group].add([vi],g.weight,'REPLACE')
# Pin wrap top seam, shoulder-crossing cloth and tucked front. Leave lower wrap
# and final free pallu unsupported to fall around contact surface.
pins=obj.vertex_groups.new(name='Waist tuck and shoulder • physical pins')
for i,rr in enumerate(rows):
 for j,cc in enumerate(cols):
  if rr<=156:
   a=ss(30,39,cc)
  elif rr<=205:
   a=1.
  else:
   a=1-ss(207,226,rr)
  if a>0:pins.add([i*nu+j],a,'REPLACE')
arm=obj.modifiers.new('Approved original cloth skin guide for animated pins','ARMATURE');arm.object=r
# Use the verified continuous ribbon's original signed-clearance geometry nodes
# as the pre-solver guide, never a post-solver point clamp against support.
clear=next(m for m in source.modifiers if m.type=='NODES');new=obj.modifiers.new('Pre-solver body clearance guide','NODES');new.node_group=clear.node_group
for k in clear.keys():
 try:new[k]=clear[k]
 except:pass
source.hide_viewport=True;source.hide_render=True
# Native collision meshes. Use actual full skin + blouse, seat and floor.
for o in [skin,shirt,seat,floor]+[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')]:
 mod=o.modifiers.new('Native seated cloth collision','COLLISION')
 o.collision.thickness_outer=.003
 o.collision.thickness_inner=.002
 o.collision.cloth_friction=8
# Blender CPU native cloth, no external solver, pin animation through armature.
cm=obj.modifiers.new('Gravity-driven native seated drape','CLOTH');cs=cm.settings
cs.quality=5;cs.mass=.19;cs.tension_stiffness=24;cs.compression_stiffness=20;cs.shear_stiffness=15;cs.bending_stiffness=.15;cs.air_damping=4
cs.vertex_group_mass=pins.name;cs.pin_stiffness=1;cs.use_dynamic_mesh=False
cm.collision_settings.use_collision=True;cm.collision_settings.distance_min=.003
cm.collision_settings.collision_quality=4;cm.collision_settings.use_self_collision=True;cm.collision_settings.self_distance_min=.0025;cm.collision_settings.self_friction=8
cm.point_cache.frame_start=1;cm.point_cache.frame_end=96
sol=obj.modifiers.new('Actual fabric thin solid hem','SOLIDIFY');sol.thickness=.0018;sol.offset=0
# Review camera. Use actual source lights, native render with low resolution.
s.frame_start=1;s.frame_end=96;s.render.fps=24;s.render.fps_base=1
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=4;s.cycles.use_denoising=True
def camera(angle):
 theta=math.radians(angle);d=(F*math.cos(theta)+L*math.sin(theta));t=P.copy();t.z=.72;t+=F*.06
 cam=s.camera;cam.animation_data_clear();cam.location=t+d*2.25+U*.25;cam.rotation_quaternion=(t-cam.location).to_track_quat('-Z','Y');cam.data.type='PERSP';cam.data.lens=45
camera(28)
# Cache sim via sequential frames; save static native file and actual PNG.
# capture true simulated vertex grids in cache-independent arrays.
audit=[];sel=[1,24,40,55,70,84,96]
def row(f):
 vv,ff,bt=geom(obj);_,_,st=geom(seat);_,_,sk=geom(skin);_,_,sh=geom(shirt)
 return {'frame':f,'skin':len(bt.overlap(sk)),'blouse':len(bt.overlap(sh)),'seat':len(bt.overlap(st)),'min_z':min(v.z for v in vv),'nverts':len(vv),'min_seat_skin':len(st.overlap(sk))}
for f in range(1,97):
 s.frame_set(f);bpy.context.view_layer.update()
 # force evaluated physical result each frame
 e=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());_ =len(e.data.vertices)
 if f in sel:
  rr=row(f);print('AUDIT',rr,flush=True);audit.append(rr)
 if f in [70,96]:
  vv,ff=ev(obj);np.savez_compressed(str(HERE/f'sim_eval_{f}.npz'),vertices=np.array(vv),faces=np.array(ff))
# render final frame two actual angles before any further production.
for a,n in [(28,'threequarter'),(86,'side'),(155,'rear')]:
 camera(a);s.frame_set(96);bpy.context.view_layer.update()
 s.render.filepath=str(HERE/f'seat_candidate_{n}.png');bpy.ops.render.render(write_still=True)
(HERE/'seat_native_sim_qa.json').write_text(json.dumps({'support_top':top,'seat_center':list(C),'samples':audit,'samples_grid':[nv,nu],'source_shape_w':wshape},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Native_Seat_Sim_Candidate.blend'),compress=True)
