"""Bounded static gravity settle of exact connected V2 source topology with
the actual skinned body, blouse, real seat/four legs and floor colliders.
No moving pose, no pointwise seat clamp or fabricated collision claims."""
import bpy,math,time,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(1);r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];cloth=next(o for o in s.objects if o.name.startswith('Lakshmi seated saree'));seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
# Exact independently authored low-bend resting hand pose, unchanged approved rig.
with bpy.data.libraries.load(str(HERE/'Native_Seat_Shell_V3.blend'),link=False) as (src,dst):
 dst.actions=[n for n in src.actions if n=='Independent seated static support native pose']
assert len(dst.actions)==1
r.animation_data.action=dst.actions[0]
for o in s.objects:
 if any(x in o.name.lower() for x in ['pitcher','buttermilk','churn']):o.animation_data_clear();o.hide_render=True;o.hide_viewport=True
s.frame_set(1);bpy.context.view_layer.update()
def evalmesh(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices], [tuple(f.vertices)for f in m.polygons],[p.material_index for p in m.polygons]
 finally:e.to_mesh_clear()
def tree(o):
 v,p,_=evalmesh(o); return BVHTree.FromPolygons(v,p)
# freeze *actual posed* collision geometry once, avoid every frame triggering
# thousands of animated actor dependencies. These are exact proxy copies.
colliders=[]
for src in [skin,shirt,seat,*legs,floor]:
 v,p,_=evalmesh(src);me=bpy.data.meshes.new('Exact seated physical collider '+src.name);me.from_pydata(v,[],p);me.update();o=bpy.data.objects.new(me.name,me);s.collection.objects.link(o);o.hide_render=True;o.display_type='WIRE';o.modifiers.new('Native cloth collision','COLLISION');o.collision.thickness_outer=.004;o.collision.thickness_inner=.004;o.collision.cloth_friction=8
 colliders.append(o)
# mesh from exact continuous native cloth control vertices. Preserve all 40
# true shared waist tuck faces; no rectangular sampling across broken seam.
me=cloth.data.copy();sim=bpy.data.objects.new('Bounded native physical seated cloth',me);s.collection.objects.link(sim);cloth.hide_render=True;cloth.hide_viewport=True
def ss(a,b,x):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
pins=sim.vertex_groups.new(name='Actual waist tuck and shoulder hold')
for i in range(len(me.vertices)):
 rr=i//41;cc=i%41
 if rr<=156:a=ss(34,40,cc)*.97
 elif rr<=210:a=.95*ss(179,194,rr)*(1-ss(200,210,rr))
 else:a=0
 if a>.01:pins.add([i],a,'REPLACE')
cm=sim.modifiers.new('Real Blender gravity cloth settle','CLOTH');cs=cm.settings
cs.quality=4;cs.mass=.18;cs.air_damping=8;cs.time_scale=.65
cs.tension_stiffness=40;cs.compression_stiffness=30;cs.shear_stiffness=25;cs.bending_stiffness=.25;cs.vertex_group_mass=pins.name;cs.pin_stiffness=1
cm.collision_settings.use_collision=True;cm.collision_settings.distance_min=.004;cm.collision_settings.collision_quality=3;cm.collision_settings.use_self_collision=True;cm.collision_settings.self_distance_min=.002
cm.point_cache.frame_start=1;cm.point_cache.frame_end=32
s.frame_start=1;s.frame_end=32;s.render.fps=24
# Keep actor transforms stable; source pose has one keyframe. Actual total
# collisions independently assessed on evaluated midsurface.
sel=[1,4,8,12,16,20,24,28,32];stats=[]
for f in range(1,33):
 s.frame_set(f);bpy.context.view_layer.update();ev=sim.evaluated_get(bpy.context.evaluated_depsgraph_get());_=len(ev.data.vertices)
 if f in sel:
  t=tree(sim);cnt=[len(t.overlap(tree(o)))for o in colliders];print('SETTLE',f,cnt,flush=True);stats.append([f,cnt])
# Capture static actual physical result as source editable mesh; preserve physics
# modifier and exact source topology in native diagnostic file as well.
v,p,mats=evalmesh(sim);snap=bpy.data.meshes.new('Actual frame32 settled cotton');snap.from_pydata(v,[],p);snap.update();out=bpy.data.objects.new('Actual native settled seated cotton • review only',snap);s.collection.objects.link(out)
for m in sim.data.materials:snap.materials.append(m)
for q,i in zip(snap.polygons,mats):q.material_index=i;q.use_smooth=True
sim.hide_render=True;sim.hide_viewport=True
sub=out.modifiers.new('Settled cloth soft surface','SUBSURF');sub.levels=1;sub.render_levels=1
sol=out.modifiers.new('Real cloth thickness','SOLIDIFY');sol.thickness=.0018;sol.offset=0
bpy.context.view_layer.update();t=tree(out);cnt=[len(t.overlap(tree(o)))for o in colliders];print('FINAL',cnt,flush=True)
(HERE/'settled_native_qa.json').write_text(json.dumps({'sampled_midsurface_pairs':stats,'final_solid_pairs':cnt,'collider_names':[o.name for o in colliders],'source':'V2 exact native topology, V3 native hand pose, physical static solve'},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Native_Seat_Physical_Settle.blend'),compress=True)
F=Vector((-.858,-.514,0)).normalized();L=Vector((0,0,1)).cross(F);U=Vector((0,0,1));P=r.pose.bones['pelvis'].head.copy()
s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100
for a,n in [(28,'threequarter'),(86,'side'),(155,'rear')]:
 d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=P.copy();t.z=.63;t+=F*.08;c=s.camera;c.animation_data_clear();c.location=t+d*2.6+U*.2;c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40;s.render.filepath=str(HERE/f'seated_native_settle_{n}.png');bpy.ops.render.render(write_still=True)
