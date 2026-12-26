"""Bounded final seat-contact experiment, not an accepted seated solution.
Preserve static mesh via frame gate; project trapped cloth towards an actual
support top or nearest free edge, not nearest face normal. No support changes.
"""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(parents=True,exist_ok=True);ref=json.loads(Path(args[1]).read_text())
s=bpy.context.scene;c=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
cloth=next(o for o in c.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render);skin=next(o for o in c.objects if o.name.startswith('Lakshmi master collision reference'));shirt=next(o for o in c.objects if o.name.startswith('Lakshmi connected fitted blouse'));seat=next(o for o in s.objects if o.name.startswith('Diagnostic seat support'))
def mesh(o,dg=None):
 dg=dg or bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh()
 try:
  v=[e.matrix_world@x.co for x in m.vertices];p=[tuple(f.vertices)for f in m.polygons];return v,p,BVHTree.FromPolygons(v,p)
 finally:e.to_mesh_clear()
F=Vector(ref['forward']);F.z=0;F.normalize();L=Vector((0,0,1)).cross(F);C=seat.location.copy();sv,_,_=mesh(seat)
top=max(q.z for q in sv);bottom=min(q.z for q in sv);D=max(abs((q-C).dot(F))for q in sv)+.008;W=max(abs((q-C).dot(L))for q in sv)+.008
print('SUPPORT',C[:],top,bottom,D,W,flush=True)
def audit(f):
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v,p,t=mesh(cloth,dg);_,_,bt=mesh(skin,dg);_,_,ht=mesh(shirt,dg);_,_,st=mesh(seat,dg)
 return {'frame':f,'saree_skin':len(t.overlap(bt)),'blouse_skin':len(ht.overlap(bt)),'saree_blouse':len(t.overlap(ht)),'cloth_support_pairs':len(t.overlap(st)),'skin_support_pairs':len(bt.overlap(st)),'max_edge_m':max((v[x]-v[y]).length for face in p for x,y in zip(face,face[1:]+face[:1])),'cloth_z_min':min(q.z for q in v)}
frames=[1,132,138,144,150,156];before=[audit(f)for f in frames]
# All positions in world space (cloth object identity). The correction is
# activated only during the seated transition, and uses real footprint bounds.
assert cloth.matrix_world.translation.length<1e-5
g=bpy.data.node_groups.new('Directed finite seat footprint contact','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
n=g.nodes;l=g.links;inp=n.new('NodeGroupInput');end=n.new('NodeGroupOutput');pos=n.new('GeometryNodeInputPosition').outputs[0];st=n.new('GeometryNodeSetPosition');l.new(inp.outputs['Geometry'],st.inputs['Geometry']);l.new(st.outputs[0],end.inputs['Geometry'])
def link(x,s):
 if isinstance(x,bpy.types.NodeSocket):l.new(x,s)
 else:s.default_value=x
def m(op,a,b=0):
 q=n.new('ShaderNodeMath');q.operation=op;link(a,q.inputs[0]);link(b,q.inputs[1]);return q.outputs[0]
def v(op,a,b):
 q=n.new('ShaderNodeVectorMath');q.operation=op;link(a,q.inputs[0]);link(b,q.inputs['Scale'] if op=='SCALE' else q.inputs[1]);return q.outputs['Value'] if op=='DOT_PRODUCT' else q.outputs[0]
rel=v('SUBTRACT',pos,C);df=v('DOT_PRODUCT',rel,F);dl=v('DOT_PRODUCT',rel,L)
sep=n.new('ShaderNodeSeparateXYZ');l.new(pos,sep.inputs[0]);z=sep.outputs['Z']
fd=m('SUBTRACT',D,m('ABSOLUTE',df));ld=m('SUBTRACT',W,m('ABSOLUTE',dl));up=m('SUBTRACT',top+.005,z);side=m('MINIMUM',fd,ld)
# Finite footprint selection, top projection when closer and directed outwards
# otherwise. Clearance padding prevents thickness from re-entering timber.
active=m('MULTIPLY',m('GREATER_THAN',fd,0),m('GREATER_THAN',ld,0));active=m('MULTIPLY',active,m('GREATER_THAN',up,0))
# Below underside only redirect near support skirt, not harmless low hem.
active=m('MULTIPLY',active,m('GREATER_THAN',z,bottom-.04))
time=n.new('GeometryNodeInputSceneTime').outputs['Frame'];gate=m('MINIMUM',1,m('MAXIMUM',0,m('DIVIDE',m('SUBTRACT',time,132),6)));active=m('MULTIPLY',active,gate)
is_top=m('LESS_THAN',up,side);front=m('LESS_THAN',fd,ld)
dirf=m('MULTIPLY',m('SIGN',df),fd);dirl=m('MULTIPLY',m('SIGN',dl),ld)
du=m('MULTIPLY',m('MINIMUM',up,.08),is_top);h=m('SUBTRACT',1,is_top)
dx=m('MULTIPLY',m('MULTIPLY',dirf,front),h);dy=m('MULTIPLY',m('MULTIPLY',dirl,m('SUBTRACT',1,front)),h)
offset=v('ADD',v('ADD',v('SCALE',F,dx),v('SCALE',L,dy)),v('SCALE',(0,0,1),du));offset=v('SCALE',offset,active);l.new(offset,st.inputs['Offset'])
mod=cloth.modifiers.new('Directed seat footprint gated diagnostic','NODES');mod.node_group=g
after=[audit(f)for f in frames]
print('BEFORE',before,flush=True);print('AFTER',after,flush=True)
(out/'directed_support_qa.json').write_text(json.dumps({'support_center':list(C),'top':top,'bottom':bottom,'half_depth_margin':D,'half_width_margin':W,'before':before,'after':after},indent=2)+'\n')
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(out/'Directed_Seat_Probe.blend'),compress=True)
cam=s.camera;full=Vector(ref['full_target']);s.cycles.samples=4
for angle,name in [(28,'three_quarter'),(270,'side')]:
 t=math.radians(angle);ray=Vector((F.x*math.cos(t)-F.y*math.sin(t),F.x*math.sin(t)+F.y*math.cos(t),.025)).normalized();target=full-F*.03;target.z=.78;cam.location=target+ray*ref['full_distance']*.86;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');d=out/name;d.mkdir(exist_ok=True);s.frame_set(156);s.render.filepath=str(d/'0156.png');bpy.ops.render.render(write_still=True)
