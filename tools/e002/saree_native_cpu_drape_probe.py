import bpy, math, json, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
r=next(o for o in col.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render)
p=next(o for o in col.objects if o.name.startswith('Lakshmi master collision reference'))
shirt=next(o for o in col.objects if o.name.startswith('Lakshmi connected fitted blouse'))
# actual posed world-space geometry; retain a frozen collision body and blouse
dg=bpy.context.evaluated_depsgraph_get()
def evalmesh(o):
 e=o.evaluated_get(dg);m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons]
 finally:e.to_mesh_clear()
def newmesh(name,v,f):
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 o=bpy.data.objects.new(name,m);s.collection.objects.link(o);return o
def collider(name,v,f):
 o=newmesh(name,v,f);o.modifiers.new('Physical body collision','COLLISION');o.collision.thickness_outer=.004;o.hide_render=True;return o
for o in [p,shirt]:
 vs,fs=evalmesh(o);collider('Static collision '+o.name,vs,fs)
# capture actual rigged mid-surface (pre-subdivision/clearance and thickness)
mods=[m for m in r.modifiers if m.type!='ARMATURE']
for m in mods:m.show_viewport=False
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
verts,faces=evalmesh(r)
nu=r['cloth_cross_width_samples'];n=r['cloth_length_samples']
if n!=275 or r.get('cloth_topology')=='continuous_visible_tuck_shell':raise ValueError('Historical ribbon2 experiment only. New tuck topology needs a new solver probe after design approval.')
row0=234
first=row0*nu;local=verts[first:];lf=[tuple(x-first for x in f) for f in faces if min(f)>=first]
tail=newmesh('Actual rear pallu native Blender cloth settle test',local,lf)
# The underlying wrap mid-surface is a static collision layer, not a skin
# projection; the test is isolated and never changes the production mesh.
lf0=[f for f in faces if max(f)<157*nu]
collider('Static gathered waist collision',verts[:157*nu],lf0)
g=tail.vertex_groups.new(name='Pin shoulder attachment')
for i in range(len(local)):
 j=i//nu;w=max(0.,min(1.,(6-j)/3))
 if w>0:g.add([i],w,'REPLACE')
c=tail.modifiers.new('Native Blender cloth CPU solver','CLOTH')
st=c.settings;st.quality=5;st.mass=.18;st.tension_stiffness=22;st.compression_stiffness=22;st.shear_stiffness=14;st.bending_stiffness=.35;st.vertex_group_mass=g.name;st.pin_stiffness=1
cs=c.collision_settings;cs.use_collision=True;cs.use_self_collision=True;cs.distance_min=.005;cs.self_distance_min=.003;cs.collision_quality=4
c.point_cache.frame_start=1;c.point_cache.frame_end=12
# Freeze all other animation; the already-posed inputs are static.
for f in range(1,13):
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=tail.evaluated_get(dg);m=e.to_mesh();q=[v.co.copy() for v in m.vertices];e.to_mesh_clear()
 print('settle',f,max((a-b).length for a,b in zip(local,q)),flush=True)
maxmove=max((a-b).length for a,b in zip(local,q));avg=sum((a-b).length for a,b in zip(local,q))/len(q)
report={'scope':'isolated static rear pallu gravity settle, actual authored pose, Blender 4.3.2 CPU, 12 frames; NOT episode motion or full saree collision approval','pinned_rows':4,'vertices':len(q),'frames':12,'max_displacement_m':maxmove,'mean_displacement_m':avg}
(out/'native_cpu_cloth_test.json').write_text(json.dumps(report,indent=2)+'\n')
# Preserve isolated test coordinates for comparison. No source modification.
(out/'native_cpu_tail_points.json').write_text(json.dumps([list(v) for v in q]))
