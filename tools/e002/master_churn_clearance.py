"""Evaluate real ceramic/support ↔ visible actor/garment topology in world space."""
import bpy,sys,json,pathlib
from mathutils.bvhtree import BVHTree
def _evaluated(ob,dg):
 ev=ob.evaluated_get(dg);m=ev.to_mesh();vv=[ev.matrix_world@v.co for v in m.vertices];pp=[tuple(p.vertices) for p in m.polygons];ev.to_mesh_clear()
 return vv,pp,BVHTree.FromPolygons(vv,pp,all_triangles=False)
def audit_churn(scene,dg,measure_distance=False):
 names=[o for o in scene.objects if o.name.startswith('Traditional buttermilk churn') or o.name.startswith('Churning low stone support')]
 if not names:return {'status':'outside_courtyard'}
 if len(names)!=2:raise ValueError('expected one actual ceramic vessel and one physical support')
 col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'));rig=next(o for o in col.objects if o.type=='ARMATURE')
 actors=[o for o in scene.objects if o.type=='MESH' and not o.hide_render and any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)]
 targets=[(o.name,*_evaluated(o,dg)) for o in actors];rows=[]
 for ob in names:
  vv,pp,tree=_evaluated(ob,dg)
  for name,verts,polys,other in targets:
   overlaps=len(tree.overlap(other));dist=min((tree.find_nearest(v)[3] for v in verts),default=None) if measure_distance else None
   rows.append({'prop':ob.name,'actor_surface':name,'triangle_overlap_pairs':overlaps,'nearest_vertex_surface_m':dist})
 return {'scope':'real evaluated ceramic and pedestal surfaces vs actual body and visible skinned garment meshes at this pose','rows':rows,'all_zero_overlap':all(r['triangle_overlap_pairs']==0 for r in rows)}
if __name__=='__main__':
 out=pathlib.Path(sys.argv[sys.argv.index('--')+1]);result=audit_churn(bpy.context.scene,bpy.context.evaluated_depsgraph_get(),True)
 out.write_text(json.dumps(result,indent=2)+'\n')
