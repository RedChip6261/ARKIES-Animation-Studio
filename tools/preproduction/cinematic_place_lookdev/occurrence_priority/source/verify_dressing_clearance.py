"""Narrow evaluated native BVH clearance test for staged E003 foliage/food props and E005 well against canonical frontages."""
import bpy,json,pathlib,sys
from mathutils.bvhtree import BVHTree
B=pathlib.Path(__file__).resolve().parents[2]/'occurrence_priority';key=sys.argv[sys.argv.index('--')+1];s=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
def tree(o):
 ev=o.evaluated_get(deps);me=ev.to_mesh();v=[ev.matrix_world@v.co for v in me.vertices];p=[tuple(p.vertices) for p in me.polygons];b=BVHTree.FromPolygons(v,p);ev.to_mesh_clear();return b
dress=[o for o in s.objects if o.type=='MESH' and o.name.startswith('DRESSING | '+key)]
houses=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('P02 House frontage','P03 House frontage'))]
assert dress and houses
D=[(o.name,tree(o)) for o in dress];H=[(o.name,tree(o)) for o in houses];hits=[]
for a,at in D:
 for b,bt in H:
  n=len(at.overlap(bt))
  if n:hits.append({'dressing':a,'house':b,'overlap_pairs':n})
report={'occurrence_id':key,'scope':'Evaluated native Blender mesh BVH: all DRESSING groups versus exact P02/P03 house frontage meshes. Not general collision guarantee or character test. Mesh surface intersections only.','dressing_groups':len(D),'house_groups':len(H),'group_pair_tests':len(D)*len(H),'intersecting_group_pairs':hits,'pass':not hits}
(B/'qa'/('clearance_'+key+'.json')).write_text(json.dumps(report,indent=2));print(report,flush=True)
if hits:sys.exit(3)
