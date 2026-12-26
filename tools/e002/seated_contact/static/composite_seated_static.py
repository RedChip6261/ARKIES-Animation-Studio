"""New seated-specific static asset: preserve actual physically settled lower
fabric (zero support crossings) and rebuild upper strip from stable measured
surface over the real waist seam. Not a new simulation, no seat point pushes."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(32)
r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];base=next(o for o in s.objects if o.name.startswith('Lakshmi seated saree'));settled=next(o for o in s.objects if o.name.startswith('Actual native settled'));reference=bpy.data.objects['Lakshmi continuous woven saree ribbon'];seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
assert len(base.data.vertices)==len(settled.data.vertices)==9881
def ss(a,b,x):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
V=[v.co.copy() for v in settled.data.vertices];B=[v.co.copy()for v in base.data.vertices]
# Retain actual physically settled lower cloth, but stabilize waist edge
# through last 3 cross-width samples. This restores native source style and
# maintains a continuous mesh over the exact sewn shared seam.
for i in range(157):
 for j in range(41):
  k=i*41+j;V[k]=V[k].lerp(B[k],ss(36,40,j)*.8)
tuck=list(reference['visible_tuck_vertex_indices']);D=[V[k]-B[k]for k in tuck]
# Restore stable continuous upper strip on actual settled waist and preserve
# physically settled rear tail. All new strip coordinates derived before
# final solid thickness. The 40 original shared edge polygons are retained.
for i in range(157,241):
 for j in range(41):
  k=i*41+j;q=B[k]+D[j]*(1-ss(157,172,i));f=ss(212,230,i)
  V[k]=q.lerp(V[k],f)
faces=[tuple(p.vertices)for p in settled.data.polygons];me=bpy.data.meshes.new('Dedicated seated cotton • actual settled lap and reconstructed upper strip');me.from_pydata(V,[],faces);me.update();out=bpy.data.objects.new('Seated dedicated fabric • physical lap + stable pallu',me);s.collection.objects.link(out)
for m in settled.data.materials:me.materials.append(m)
for p,sp in zip(me.polygons,settled.data.polygons):p.material_index=sp.material_index;p.use_smooth=True
settled.hide_render=True;settled.hide_viewport=True;base.hide_render=True;base.hide_viewport=True
sub=out.modifiers.new('Soft seated cloth surface','SUBSURF');sub.levels=1;sub.render_levels=1
# Existing approved body clearance only; no support projection. Physical lap
# is already clear of seat and legs in source. Keep genuine fine thickness.
clear=next(m for m in reference.modifiers if m.type=='NODES');ng=out.modifiers.new('Approved body surface clearance','NODES');ng.node_group=clear.node_group
for k in clear.keys():
 try:ng[k]=clear[k]
 except:pass
sol=out.modifiers.new('Actual woven cloth thickness','SOLIDIFY');sol.thickness=.0018;sol.offset=0
def mesh(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 v=[e.matrix_world@x.co for x in m.vertices];p=[tuple(f.vertices)for f in m.polygons];e.to_mesh_clear();return v,p,BVHTree.FromPolygons(v,p)
bpy.context.view_layer.update();v,p,t=mesh(out);_,_,st=mesh(skin);_,_,bt=mesh(shirt);_,_,tt=mesh(seat)
byz={}
for name,tree in [('skin',st),('blouse',bt),('seat',tt)]:
 counts={}
 for i,j in t.overlap(tree):
  z=sum(v[k].z for k in p[i])/len(p[i]);bin=round(math.floor(z/.1)*.1,2);counts[str(bin)]=counts.get(str(bin),0)+1
 byz[name]=counts
q={'skin':len(t.overlap(st)),'blouse':len(t.overlap(bt)),'seat':len(t.overlap(tt)),'legs':sum(len(t.overlap(mesh(o)[2]))for o in legs),'floor':len(t.overlap(mesh(floor)[2])),'seat_skin':len(tt.overlap(st)),'regions_by_z':byz}
print('COMPOSITE QA',q,flush=True);(HERE/'composite_seated_qa.json').write_text(json.dumps(q,indent=2)+'\n')
F=Vector((-.858,-.514,0)).normalized();L=Vector((0,0,1)).cross(F);U=Vector((0,0,1));P=r.pose.bones['pelvis'].head.copy()
s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.frame_start=32;s.frame_end=32
def cam(a):
 d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=P.copy();t.z=.63;t+=F*.08;c=s.camera;c.animation_data_clear();c.location=t+d*2.6+U*.2;c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40
cam(28);bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Composite_Seated_Static.blend'),compress=True)
for a,n in [(28,'threequarter'),(86,'side'),(155,'rear')]:
 cam(a);s.render.filepath=str(HERE/f'composite_seated_{n}.png');bpy.ops.render.render(write_still=True)
