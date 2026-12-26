"""Optional isolated seated fine support refinement, diagnostic only.
Subdivide existing pose-corrected cloth before bounded contact against actual
timber support, then body clearance. Never applied to approved standing mesh.
"""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from master_clothing import _clearance_nodes
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True);ref=json.loads(Path(args[1]).read_text())
s=bpy.context.scene;c=next(c for c in s.collection.children if c.name.startswith('Independent Lakshmi'))
cloth=next(o for o in c.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render)
skin=next(o for o in c.objects if o.name.startswith('Lakshmi master collision reference'));shirt=next(o for o in c.objects if o.name.startswith('Lakshmi connected fitted blouse'));seat=next(o for o in s.objects if o.name.startswith('Diagnostic seat support'))
def cap(mod,max_move):
 g=mod.node_group;n=g.nodes;l=g.links;st=next(x for x in n if x.bl_idname=='GeometryNodeSetPosition');pos=next(x for x in n if x.bl_idname=='GeometryNodeInputPosition');desired=st.inputs['Position'].links[0].from_socket
 d=n.new('ShaderNodeVectorMath');d.operation='SUBTRACT';l.new(desired,d.inputs[0]);l.new(pos.outputs[0],d.inputs[1])
 length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(d.outputs[0],length.inputs[0])
 safe=n.new('ShaderNodeMath');safe.operation='MAXIMUM';safe.inputs[1].default_value=1e-8;l.new(length.outputs['Value'],safe.inputs[0])
 ratio=n.new('ShaderNodeMath');ratio.operation='DIVIDE';ratio.inputs[0].default_value=max_move;l.new(safe.outputs[0],ratio.inputs[1])
 cut=n.new('ShaderNodeMath');cut.operation='MINIMUM';cut.inputs[1].default_value=1.;l.new(ratio.outputs[0],cut.inputs[0])
 sc=n.new('ShaderNodeVectorMath');sc.operation='SCALE';l.new(d.outputs[0],sc.inputs[0]);l.new(cut.outputs[0],sc.inputs['Scale'])
 add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(pos.outputs[0],add.inputs[0]);l.new(sc.outputs[0],add.inputs[1]);l.new(add.outputs[0],st.inputs['Position'])
sub=cloth.modifiers.new('Seated support-local fine sampling','SUBSURF');sub.subdivision_type='SIMPLE';sub.levels=1;sub.render_levels=1
_clearance_nodes(cloth,seat,.0035);sup=cloth.modifiers[-1];sup.name='Bounded seat contact refinement';cap(sup,.025)
_clearance_nodes(cloth,skin,.009);bod=cloth.modifiers[-1];bod.name='Bounded seated body contact refinement';cap(bod,.015)
# Retain the existing approved body-clearance and thickness; add support
# refinement before thickness only on the isolated seated probe.
solid=next(x for x in cloth.modifiers if x.type=='SOLIDIFY')
cloth.modifiers.move(cloth.modifiers.find(sub.name),cloth.modifiers.find(solid.name))
cloth.modifiers.move(cloth.modifiers.find(sup.name),cloth.modifiers.find(solid.name))
cloth.modifiers.move(cloth.modifiers.find(bod.name),cloth.modifiers.find(solid.name))
print([(m.name,m.type)for m in cloth.modifiers],flush=True)
def mesh(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh()
 try:
  v=[e.matrix_world@x.co for x in m.vertices];p=[tuple(f.vertices)for f in m.polygons];return v,p,BVHTree.FromPolygons(v,p)
 finally:e.to_mesh_clear()
end=s.frame_end;frames=[1,end-18,end-12,end-6,end];rows=[]
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v,p,t=mesh(cloth,dg);_,_,bt=mesh(skin,dg);_,_,ht=mesh(shirt,dg);_,_,st=mesh(seat,dg)
 row={'frame':f,'saree_skin':len(t.overlap(bt)),'blouse_skin':len(ht.overlap(bt)),'saree_blouse':len(t.overlap(ht)),'cloth_support_pairs':len(t.overlap(st)),'skin_support_pairs':len(bt.overlap(st)),'max_edge_m':max((v[x]-v[y]).length for face in p for x,y in zip(face,face[1:]+face[:1])),'cloth_z_min':min(q.z for q in v)}
 rows.append(row);print('FINE SUPPORT QA',row,flush=True)
(out/'seat_support_fine_probe_qa.json').write_text(json.dumps(rows,indent=2)+'\n')
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(out/'Fine_Seat_Support_Probe.blend'),compress=True)
cam=s.camera;F=Vector(ref['forward']);full=Vector(ref['full_target']);s.cycles.samples=4
for angle,name in [(28,'three_quarter'),(270,'side')]:
 t=math.radians(angle);ray=Vector((F.x*math.cos(t)-F.y*math.sin(t),F.x*math.sin(t)+F.y*math.cos(t),.025)).normalized();target=full-F*.03;target.z=.78;cam.location=target+ray*ref['full_distance']*.86;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');d=out/name;d.mkdir(exist_ok=True)
 s.frame_set(end);s.render.filepath=str(d/f'{end:04d}.png');bpy.ops.render.render(write_still=True)
