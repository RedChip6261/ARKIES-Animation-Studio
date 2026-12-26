import bpy,json,numpy as np,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import mesh,bvh
s=bpy.context.scene;cup=bpy.data.objects['Buttermilk cup'];milk=bpy.data.objects['Buttermilk inside cup'];hidden={o.name:o.hide_viewport for o in s.objects}
# Actual object/shape-key evaluation. Unrelated rig and environmental meshes are omitted only from this liquid-only check; full actor audit separate.
for o in s.objects:
 if o not in [cup,milk]:o.hide_viewport=True
bpy.context.view_layer.update();z=[.006,.012,.018,.04,.069,.086,.094];r=[.021,.025,.030,.036,.042,.041,.043];rows=[];from mathutils import Vector
cm=cup.data;cm.calc_loop_triangles();local_v=np.array([v.co[:]for v in cm.vertices]);local_f=np.array([t.vertices[:]for t in cm.loop_triangles]);outer=bvh(local_v,local_f)
for f in range(s.frame_start,s.frame_end+1):
 s.frame_set(f);bpy.context.view_layer.update();v,faces=mesh(milk);cv,cf=mesh(cup);M=np.array(cup.matrix_world.inverted());p=v@M[:3,:3].T+M[:3,3];rad=np.linalg.norm(p[:,:2],axis=1);rr=np.interp(p[:,2],z,r,left=0,right=0);spill=float(max(0,np.max(rad-rr)));spread=float(np.ptp(v[:,2]));margins=[]
 for q,radial in zip(p,rad):
  if radial<1e-5:continue
  D=Vector((q[0]/radial,q[1]/radial,0));origin=D*.20+Vector((0,0,q[2]));hit=outer.ray_cast(origin,-D)[0]
  if hit is not None:margins.append(math.hypot(hit.x,hit.y)-radial)
 row={'frame':f,'world_plane_z_spread_mm':1000*spread,'outside_inner_profile_mm':1000*spill,'min_local_z':float(p[:,2].min()),'max_local_z':float(p[:,2].max()),'cup_wall_crossings':len(bvh(v,faces).overlap(bvh(cv,cf))),'min_actual_outer_wall_margin_mm':1000*min(margins)if margins else None};rows.append(row)
json.dump(rows,open('handoff_liquid_plane_all_qa.json','w'),indent=2);print('LIQUID',len(rows),'max plane mm',max(r['world_plane_z_spread_mm']for r in rows),'max outside mm',max(r['outside_inner_profile_mm']for r in rows),'cup-wall intersections',sum(r['cup_wall_crossings']for r in rows),'min actual outer mm',min(r['min_actual_outer_wall_margin_mm']for r in rows if r['min_actual_outer_wall_margin_mm'] is not None),flush=True)
