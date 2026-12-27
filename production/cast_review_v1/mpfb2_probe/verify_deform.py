import bpy, pathlib, json, math
D=pathlib.Path(__file__).resolve().parent
h=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('MPFB2 independent elderly'))
r=next(o for o in bpy.data.objects if o.type=='ARMATURE')
db={b.name for b in r.data.bones if b.use_deform}
gmap={g.index:g.name for g in h.vertex_groups if g.name in db}
withweights=[v.index for v in h.data.vertices if any(g.group in gmap and g.weight>1e-5 for g in v.groups)]
finger=r.pose.bones['finger2-2.L']
targets=[v.index for v in h.data.vertices if any(g.group in gmap and gmap[g.group]==finger.name and g.weight>.05 for g in v.groups)]
def snapshot():
 bpy.context.view_layer.update();o=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.to_mesh();a=[v.co.copy() for v in m.vertices];o.to_mesh_clear();return a
base=snapshot();finger.rotation_mode='XYZ';finger.rotation_euler[0]=math.radians(20);after=snapshot()
delta=[(after[i]-base[i]).length for i in targets if i<len(after) and len(after)==len(base)]
report={'deform_bones':len(db),'vertices_assigned_nonzero_deform_bone_weight':len(withweights),'all_vertices_including_helpers':len(h.data.vertices),'finger_test':finger.name,'finger_rotation_deg':20,'target_vertices':len(targets),'evaluated_mesh_before_after_vertex_count':[len(base),len(after)],'target_nonzero_displacements':sum(x>1e-6 for x in delta),'target_max_displacement_m':max(delta,default=0),'scope':'No skin collision, finger shape aesthetics or movement approval implied.'}
(D/'MPFB2_WEIGHTED_DEFORMATION_PROOF.json').write_text(json.dumps(report,indent=2))
print(report,flush=True)
