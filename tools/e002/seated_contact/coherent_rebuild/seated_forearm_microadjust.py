"""Final bounded right arm contact micro-adjustment: fixed bone lengths and actual pallu/blouse surfaces."""
import bpy,numpy as np,math,json,sys,time
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent))
from elder_native_pose import capture,basis_capture,restore,arm_target,apply_absolute
src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=bpy.data.objects['Seated coherent continuous saree surface'];shirt=bpy.data.objects['Seated coherent fitted maroon blouse'];body=bpy.data.objects['Lakshmi unique elderly female body']
F=Vector((-.858,-.514,0)).normalized();U=Vector((0,0,1));L=U.cross(F)
cv,cf,*_=evaluated(cloth,-1);ct=bvh(cv,cf);fv,ff,*_=evaluated(cloth);ft=bvh(fv,ff);bv,bf,*_=evaluated(shirt);bt=bvh(bv,bf)
row=np.empty(len(cv),np.float32);cloth.data.attributes['source continuous row'].data.foreach_get('value',row);lt=bvh(cv,cf[np.all(row[cf]<156.99,axis=1)])
G={g.index:g.name for g in skin.vertex_groups};arm=[];hand=[]
for x in skin.data.vertices:
 a=sum(w.weight for w in x.groups if G[w.group].startswith('r-')and any(t in G[w.group]for t in ('upper_arm','forearm','hand','finger')))
 b=sum(w.weight for w in x.groups if G[w.group].startswith('r-')and any(t in G[w.group]for t in ('hand','finger')))
 arm.append(a>.2);hand.append(b>.5)
arm=np.array(arm);hand=np.array(hand)
oldact=r.animation_data.action;oldact.use_fake_user=True;pose=basis_capture(r);r.animation_data.action=None;restore(r,pose)
vis={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o not in [r,skin]:o.hide_viewport=True
skin.hide_viewport=False;r.hide_viewport=False;bpy.context.view_layer.update()
def skin_geom():
 dg=bpy.context.evaluated_depsgraph_get();e=skin.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();p=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',p.ravel());mw=np.array(e.matrix_world,dtype=float);v=p@mw[:3,:3].T+mw[:3,3];f=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',f.ravel());e.to_mesh_clear();return v,f
def measure():
 vv,ff=skin_geom();b=bvh(vv,ff[np.any(arm[ff],axis=1)]);all_b=bvh(vv,ff);h=vv[hand];d=np.array([lt.find_nearest(Vector(q))[3]for q in h])
 return {'pre':len(b.overlap(ct)),'thick':len(b.overlap(ft)),'lower':len(b.overlap(lt)),'blouse':len(all_b.overlap(bt)),'near_mm':float(d.min()*1000),'p20_mm':float(np.quantile(d,.2)*1000)}
base=measure();print('BASE',base,flush=True);orig=capture(r);sd='r';H0=orig[sd+'-hand'];W0=H0.translation.copy();oldY=H0.to_quaternion()@Vector((0,1,0))
best=None;trials=0
for dx in [0,.012,.024,-.012,-.024]:
 for dy in [0,.012,-.012,.024,-.024]:
  for dz in [0,.006,.012,-.006,-.012]:
   for sw in [0,-10,10,-20,20]:
    restore(r,pose);off=F*dx-L*dy+U*dz;H=H0.copy();H.translation=W0+off
    try:
     M=arm_target(r,sd,orig,H,sw);E=M[sd+'-forearm'].translation;Y=(H.translation-E).normalized();de=(Y*.78+oldY*.22).normalized();H=(oldY.rotation_difference(de)@H0.to_quaternion()).to_matrix().to_4x4();H.translation=W0+off;M=arm_target(r,sd,orig,H,sw);apply_absolute(r,M)
    except ValueError:continue
    a=measure();trials+=1
    # Preserve real near-lap contact; no hovering to eliminate collisions.
    near=a['near_mm'];p20=a['p20_mm']
    if near>9 or p20>37:continue
    score=(a['lower'],a['pre']+a['thick']+a['blouse'],abs(near-3)+.28*abs(p20-18)+off.length*120+abs(sw)*.06)
    if best is None or score<best[0]:
     best=(score,a,basis_capture(r),list(off),sw);print('BEST',trials,score,a,list(off),sw,flush=True)
    if best and best[0][0]==best[0][1]==0 and best[1]['near_mm']<6:break
   if best and best[0][0]==best[0][1]==0 and best[1]['near_mm']<6:break
  if best and best[0][0]==best[0][1]==0 and best[1]['near_mm']<6:break
 if best and best[0][0]==best[0][1]==0 and best[1]['near_mm']<6:break
assert best
restore(r,best[2]);after=measure();print('FINAL',after,'trials',trials,flush=True)
for o in s.objects:o.hide_viewport=vis[o.name]
skin.hide_viewport=False;skin.hide_render=True;cloth.hide_viewport=False;shirt.hide_viewport=False;body.hide_viewport=False
r.animation_data.action=bpy.data.actions.new('Seated bounded final right forearm micro adjustment')
for b in r.pose.bones:
 for k in ('location','rotation_quaternion','scale'):b.keyframe_insert(k,frame=32,group=b.name)
s.frame_set(32);bpy.context.view_layer.update();(P/'seated_microadjust_qa.json').write_text(json.dumps({'before':base,'after':after,'offset':best[3],'swivel':best[4],'trials':trials},indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(P/'Seated_Coherent_Arm_Microadjust_REVIEW.blend'))
