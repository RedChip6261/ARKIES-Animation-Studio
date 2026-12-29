"""Fit actual registration badge to its own native tunic, preserving thickness and arm wraps."""
import bpy,numpy as np,sys,pathlib,hashlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
dest=pathlib.Path(sys.argv[sys.argv.index('--')+1]);s=pathlib.Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();old=sha(s)
badge=next(o for o in bpy.context.scene.objects if 'registration tag and arm wraps' in o.name.lower());shirt=next(o for o in bpy.context.scene.objects if 'smoothly tailored collar and sleeves' in o.name.lower())
p=lambda o:np.array([v.co[:]for v in o.data.vertices])
P=p(badge);Q=P.copy();ids=np.where(P[:,2]>1.20)[0];assert len(ids)==534
F=[tuple(x.vertices)for x in badge.data.polygons]
T=BVHTree.FromPolygons(p(shirt).tolist(),[tuple(x.vertices)for x in shirt.data.polygons],all_triangles=False)
rear=float(P[ids,1].max());g=[]
for i in ids:
 x,y,z=P[i];h,n,j,d=T.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)
 assert h is not None
 Q[i,1]=h.y-.0015-(rear-y);g.append(h.y-y)
assert not BVHTree.FromPolygons(Q.tolist(),F,all_triangles=False).overlap(T)
badge.data.vertices.foreach_set('co',Q.astype('f').ravel());badge.data.update();bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert sha(s)==old
r={'source_sha256':old,'derived_sha256':sha(dest),'moved_tag_vertices':len(ids),'arm_wrap_vertices_unchanged':len(P)-len(ids),'old_median_surface_distance_mm':float(np.median(g)*1000),'max_move_mm':float(np.linalg.norm(Q-P,axis=1).max()*1000),'new_tunic_intersections':0}
dest.with_suffix('.json').write_text(json.dumps(r,indent=2));print(r,flush=True)
