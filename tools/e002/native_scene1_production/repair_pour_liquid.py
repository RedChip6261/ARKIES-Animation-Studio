import bpy,sys,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
src=P.parent/'motion/pour_contact'
s=bpy.context.scene; cup=bpy.data.objects['Buttermilk cup']; milk=bpy.data.objects['Buttermilk inside cup']; st=bpy.data.objects['Actual buttermilk from pitcher spout']; pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip']
timeline=json.load(open(src/'native_pour_v2_timeline.json'))
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 vv=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',vv.ravel());M=np.array(ev.matrix_world);v=vv@M[:3,:3].T+M[:3,3]
 ff=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',ff.ravel());ev.to_mesh_clear()
 return v,ff
def bvh(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
base=np.array([v.co[:] for v in milk.data.vertices]);center=base.mean(0);print('MILK basis bounds',base.min(0),base.max(0),'center',center,flush=True)
assert milk.parent==cup
assert max(abs(base[:,2]-center[2]))<.00001
assert s.frame_start==1 and s.frame_end==96
# The original author wrote a world cup offset to object.location after parenting;
# convert to cup-local coordinates, preserve original radius/time, all actual hand,
# stream, cup and pot motion and action data remain unchanged. Use exact source depth.
prev=milk.animation_data.action
new=prev.copy();new.name='S1 B2 — corrected cup-local buttermilk fill';milk.animation_data.action=new
for f in range(1,97):
 row=timeline[f-1]
 milk.location=(0,0,row['fill_depth']-float(center[2]));milk.rotation_mode='QUATERNION';milk.rotation_quaternion=(1,0,0,0);milk.keyframe_insert('location',frame=f);milk.keyframe_insert('rotation_quaternion',frame=f)
for fc in new.fcurves:
 for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
# Verify actual world plane, not just object transforms. If disk within the cup,
# the nearest ring intersection is exclusively intended contact with milk surface;
# actual clay wall crossings count as failure. Check all active stream positions.
qa=[]
# isolate exact prop evaluation from unrelated heavy actors for the numerical liquid gate; restore source afterward.
visible={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o not in [cup,milk,pot,lip,st]:o.hide_viewport=True
bpy.context.view_layer.update()
for f in range(1,97):
 s.frame_set(f);bpy.context.view_layer.update();mv,mf=mesh(milk);cv,cf=mesh(cup)
 C=np.array(cup.matrix_world.inverted());ml=mv@C[:3,:3].T+C[:3,3];cl=cv@C[:3,:3].T+C[:3,3]
 z=float(ml[:,2].mean());rmax=float(np.linalg.norm(ml[:,:2],axis=1).max())
 # Actual interior cross section via radial rays from axis at the measured fill height.
 # First hit along each radial ray is inner wall (axis starts inside vessel cavity).
 CB=bvh(cv,cf);cz=cup.matrix_world@Vector((0,0,z));radial=[]
 for j in range(32):
  a=2*math.pi*j/32;d=(cup.matrix_world.to_3x3()@Vector((math.cos(a),math.sin(a),0))).normalized();hit=CB.ray_cast(cz,d,.15)
  if hit[0] is not None:radial.append(float(hit[3]))
 rmin=min(radial) if len(radial)==32 else -1
 active=not milk.hide_render;cross=len(CB.overlap(bvh(mv,mf))) if active else 0
 if active and rmin>0 and rmax>rmin-.00035:
  # Disk radius follows actual inner wall profile, preserve level/volume trend and
  # leave < 1 mm wall clearance instead of cutting through the ceramic mesh.
  shrink=(rmin-.0004)/rmax
  milk.scale.x*=shrink;milk.scale.y*=shrink;milk.keyframe_insert('scale',frame=f);bpy.context.view_layer.update()
  mv,mf=mesh(milk);ml=mv@C[:3,:3].T+C[:3,3];rmax=float(np.linalg.norm(ml[:,:2],axis=1).max());cross=len(CB.overlap(bvh(mv,mf)))
 sr=None
 if not st.hide_render:
  sv,sf=mesh(st);cc=sv.reshape(21,10,3).mean(1);end=cc[-1];endlocal=C[:3,:3]@end+C[:3,3]
  sr={'tip_xy_mm':float(np.linalg.norm(endlocal[:2])*1000),'tip_above_liquid_mm':float((endlocal[2]-z)*1000),'near_opening':bool(np.linalg.norm(endlocal[:2])<.045)}
 item={'frame':f,'visible':active,'fill_expected_m':timeline[f-1]['fill_depth'],'actual_local_z':z,'plane_span_mm':float(np.ptp(ml[:,2])*1000),'disk_radius_mm':rmax*1000,'interior_radial_min_mm':rmin*1000,'wall_cross':cross,'stream':sr}
 item['pass']=not active or (abs(z-timeline[f-1]['fill_depth'])<.00005 and np.ptp(ml[:,2])<.00005 and .004<z<float(cl[:,2].max())-.001 and rmin>rmax+.00015 and cross==0)
 qa.append(item)
 if f in [1,23,28,38,62,96] or not item['pass']:print('QA',item,flush=True)
for fc in new.fcurves:
 for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
s['review_scope']='Corrected actual cup-local liquid plane and verified all native pose fill geometry. Pour mechanics unchanged. Not full scene, no visual gate approval.'
(P/'pour_liquid_repair_qa.json').write_text(json.dumps(qa,indent=2))
print('RESULT',sum(x['pass'] for x in qa),'/',len(qa),flush=True)
for o in s.objects:o.hide_viewport=visible[o.name]
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Pour_Liquid_Contained_Candidate.blend'),compress=True)
