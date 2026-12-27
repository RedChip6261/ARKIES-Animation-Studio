"""Evaluated native rear-wall window-opening proof for midnight E008_S1, no claim of full-scene collision."""
import bpy,json,pathlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
B=pathlib.Path(__file__).resolve().parents[2]/'occurrence_priority';s=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
obs=[o for o in s.objects if o.type=='MESH' and o.name.startswith('P02 Back wall')];assert obs
bv=[]
for o in obs:
 e=o.evaluated_get(deps);m=e.to_mesh();bv.append(BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]));e.to_mesh_clear()
# Exact metadata P06 x center 2.2, back wall y=3.125. Actual aperture x[1.39,3.01], z[1.0,1.72].
# Test clear rays through interior aperture grid; compare adjacent solid wall rays.
def blocked(x,z):return any(b.ray_cast(Vector((x,2.85,z)),Vector((0,1,0)),.7)[0] is not None for b in bv)
clear=sum(not blocked(x,z) for x in (1.65,2.0,2.35,2.70) for z in (1.14,1.36,1.58))
solid=sum(blocked(x,z) for x in (.8,1.1,3.35,3.65) for z in (1.14,1.36,1.58))
r={'occurrence':'E008_S1','scope':'Actual evaluated native rear-wall mesh aperture rays; frame bars/door and full scene excluded.','aperture_rays_clear':clear,'aperture_rays_total':12,'adjacent_solid_rays_blocked':solid,'adjacent_solid_rays_total':12,'pass':clear==12 and solid==12}
(B/'qa/room_aperture_qa.json').write_text(json.dumps(r,indent=2));print(r,flush=True);assert r['pass']
