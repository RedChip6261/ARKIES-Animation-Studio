"""Retarget native resting hands around the actual static seated fabric.
The garment is frozen from the evaluated composite; no cloth is pushed to hide
arm collisions. Search small wrist offsets, fixed native lengths, preserve
approved arm and hand geometry. Static diagnostic only."""
import bpy,sys,math,json
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
from elder_native_pose import capture,basis_capture,restore,arm_target,apply_absolute
s=bpy.context.scene;s.frame_set(32);r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Seated dedicated fabric'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
F=Vector((-.858,-.514,0)).normalized();U=Vector((0,0,1));L=U.cross(F)
def mesh(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];p=[tuple(f.vertices)for f in m.polygons];ms=[f.material_index for f in m.polygons];e.to_mesh_clear();return v,p,ms
def tree(v,p):return BVHTree.FromPolygons(v,p)
v,p,mi=mesh(cloth);T=tree(v,p)
# retain exact static evaluated garment surface. No changes to any vertices.
me=bpy.data.meshes.new('Frozen composite support-aware cotton');me.from_pydata(v,[],p);me.update();out=bpy.data.objects.new('Seated cotton • preserved evaluated static surface',me);s.collection.objects.link(out)
for m in cloth.data.materials:me.materials.append(m)
for q,i in zip(me.polygons,mi):q.material_index=i;q.use_smooth=True
cloth.hide_render=True;cloth.hide_viewport=True
# classify each actual skin vertex by anatomical arm ownership, independent of
# auxiliary dual-quaternion blend weights.
G=[g.name for g in skin.vertex_groups];owner=[];hand=[]
for vg in skin.data.vertices:
 a=[sum(g.weight for g in vg.groups if G[g.group].startswith(sd+'-') and any(x in G[g.group]for x in ['upper_arm','forearm','hand','finger']))for sd in 'lr']
 b=[sum(g.weight for g in vg.groups if G[g.group].startswith(sd+'-') and any(x in G[g.group]for x in ['hand','finger']))for sd in 'lr']
 owner.append('lr'[0 if a[0]>a[1] else 1]if max(a)>.2 else '')
 hand.append('lr'[0 if b[0]>b[1] else 1]if max(b)>.5 else '')
vis={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o not in [r,skin]:o.hide_viewport=True
skin.hide_viewport=False;r.hide_viewport=False;bpy.context.view_layer.update()
def eval_counts(sd):
 vv,pp,_=mesh(skin);bv=tree(vv,pp);pairs=bv.overlap(T);n=sum(1 for i,j in pairs if any(owner[k]==sd for k in pp[i]))
 hh=[T.find_nearest(vv[i])[3]for i in range(len(vv))if hand[i]==sd]
 return n,min(hh),len(pairs)
results={}
for sd in 'lr':
 orig=capture(r);b0=basis_capture(r);old=orig[sd+'-hand'];W0=old.translation.copy();oldY=old.to_quaternion()@Vector((0,1,0));baseline=eval_counts(sd);best=None
 for dz in [.0,.010,.020,.030,.045,.060]:
  for dx in [-.020,0,.020]:
   for dy in [0,.018,.035]:
    off=U*dz+F*dx+(L if sd=='l' else -L)*dy
    restore(r,b0);H=old.copy();H.translation=W0+off
    try:
     M=arm_target(r,sd,orig,H,0);E=M[sd+'-forearm'].translation;Y=(H.translation-E).normalized();q=old.to_quaternion()
     # wrist stays close to actual forearm; preserve familiar palm roll.
     desired=(Y*.8+oldY*.2).normalized();H=(oldY.rotation_difference(desired)@q).to_matrix().to_4x4();H.translation=W0+off
     M=arm_target(r,sd,orig,H,0);apply_absolute(r,M)
    except ValueError:continue
    n,d,total=eval_counts(sd);score=(n,abs(d-.004)*1000+(off.length*1000)*.35)
    if best is None or score<best[0]:best=(score,n,d,total,off.copy(),basis_capture(r))
   if best and best[1]==0 and best[2]<.007:break
  if best and best[1]==0 and best[2]<.007:break
 assert best
 restore(r,best[-1]);results[sd]={'before':baseline,'after':[best[1],best[2],best[3]],'offset_m':list(best[4])};print('REST HAND SEARCH',sd,results[sd],flush=True)
for o in s.objects:o.hide_viewport=vis[o.name]
out.hide_viewport=False;cloth.hide_viewport=True;skin.hide_viewport=False;skin.hide_render=True
for p in r.pose.bones:
 for pr in ['location','rotation_quaternion','scale']:p.keyframe_insert(pr,frame=32,group=p.name)
bpy.context.view_layer.update()
sv,sp,_=mesh(skin);st=tree(sv,sp);bv,bp,_=mesh(shirt);bt=tree(bv,bp);tv,tp,_=mesh(seat);tt=tree(tv,tp)
counts={'skin':len(T.overlap(st)),'blouse':len(T.overlap(bt)),'seat':len(T.overlap(tt)),'legs':sum(len(T.overlap(tree(*mesh(o)[:2])))for o in legs),'floor':len(T.overlap(tree(*mesh(floor)[:2]))),'seat_skin':len(tt.overlap(st)),'native_hand_search':results}
print('SEAT STATIC POSE QA',counts,flush=True);(HERE/'seated_pose_contact_qa.json').write_text(json.dumps(counts,indent=2)+'\n')
# No geometry or shirt modifications, no full episode. Real static views.
P=r.pose.bones['pelvis'].head.copy();s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100
def camera(a):
 d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=P.copy();t.z=.63;t+=F*.08;c=s.camera;c.animation_data_clear();c.location=t+d*2.6+U*.2;c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40
camera(28);bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Seated_Static_Contact_Review.blend'),compress=True)
for a,n in [(28,'threequarter'),(86,'side'),(155,'rear')]:
 camera(a);s.render.filepath=str(HERE/f'seated_static_contact_{n}.png');bpy.ops.render.render(write_still=True)
