"""Small native elbow arc correction near free non-contact start/end poses.
No contact transforms, geometry or costume changes."""
import bpy,numpy as np,math,json,sys
from pathlib import Path
from mathutils import Quaternion,Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from elder_native_pose import capture,basis_capture,restore,arm_aim,apply_absolute
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'));bang=[o for o in s.objects if 'aged brass bangle' in o.name]
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
def BV(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
def move(ang,orig):
 p=r.pose.bones;S=p['r-upper_arm'].head.copy();W=p['r-hand'].head.copy();E=p['r-forearm'].head.copy();ax=(W-S).normalized();C=S+ax*(E-S).dot(ax);new=C+Quaternion(ax,math.radians(ang))@(E-C);m={'r-upper_arm':arm_aim(orig['r-upper_arm'],S,new),'r-forearm':arm_aim(orig['r-forearm'],new,W),'r-hand':orig['r-hand']}
 for fi in range(1,6):
  for j in range(1,4):
   n=f'r-finger-{fi}-{j}';pn=r.data.bones[n].parent.name;m[n]=m[pn]@(orig[pn].inverted()@orig[n])
 apply_absolute(r,m);return math.degrees((W-new).angle(p['r-hand'].tail-W))
rows=[]
for frame in [1,12,144]:
 s.frame_set(frame);bpy.context.view_layer.update();orig=capture(r);basis=basis_capture(r);K=BV(*mesh(hero))
 for a in [0,-4,4,-8,8,-12,12,-16,16,-20,20]:
  restore(r,basis);wa=move(a,orig)
  if wa>39:continue
  B=BV(*mesh(body));P=BV(*mesh(proxy));C=BV(*mesh(cloth));S=BV(*mesh(shirt));rings=[len(BV(*mesh(o)).overlap(B))for o in bang]
  q={'f':frame,'angle':a,'wrist':wa,'actor':len(B.overlap(K)),'cloth':len(P.overlap(C)),'shirt':len(P.overlap(S)),'rings':rings};rows.append(q);print('END',q,flush=True)
  if q['actor']==q['cloth']==q['shirt']==0 and not any(rings):break
Path('end_route_scan.json').write_text(json.dumps(rows,indent=2))
