"""Low-resolution native character-sheet renderer for the actual staged
independent Lakshmi actor. Uses the same frozen rig and camera reference;
no animation/full-episode render. Keep explicit artist approval gate.
"""
import bpy, sys, math, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True);ref=json.loads(Path(args[1]).read_text())
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
rig=next(o for o in col.objects if o.type=='ARMATURE')
body=next(o for o in col.objects if o.name.startswith('Lakshmi unique'))
poses={b.name:b.matrix_basis.copy() for b in rig.pose.bones};rig.animation_data_clear()
for b in rig.pose.bones:b.matrix_basis=poses[b.name]
if body.data.shape_keys:
 body.data.shape_keys.animation_data_clear()
 for k in body.data.shape_keys.key_blocks:
  if k.name!='Basis':k.value=0.
keep={o.name for o in col.objects}
for o in scene.objects:
 if o==rig or o.parent==rig or any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers):keep.add(o.name)
for o in list(scene.objects):
 if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True);continue
 if o.type!='CAMERA' and o.name not in keep:o.animation_data_clear();o.hide_render=True
 if o.name.startswith('Lakshmi final cheek tearline'):o.animation_data_clear();o.hide_render=True
 if o.name in keep and o.type=='CURVE':
  o.animation_data_clear()
  if getattr(o.data,'shape_keys',None):o.data.shape_keys.animation_data_clear()
bpy.context.view_layer.update()
full=Vector(ref['full_target']);face=Vector(ref['face_target']);forward=Vector(ref['forward'])
cam=scene.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.37,.43,.53,1);bg.inputs[1].default_value=.35
def area(name,loc,target,power,color,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
area('Diagnostic soft key',full+Vector((-2.4,-3.2,3.0)),full,470,(1,.86,.72),2.8)
area('Diagnostic cool fill',full+Vector((2.8,-2.,1.7)),full,220,(.78,.88,1),3)
area('Diagnostic neutral rim',full+Vector((.1,2.5,2.1)),full,160,(1,.90,.77),2)
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();lo=min((ev.matrix_world@v.co).z for v in me.vertices);ev.to_mesh_clear()
bpy.ops.mesh.primitive_plane_add(size=10,location=(full.x,full.y,lo-.008))
floor=bpy.context.object;m=bpy.data.materials.new('Neutral QA floor');m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.26,.29,.34,1);floor.data.materials.append(m)
scene.render.resolution_x=270;scene.render.resolution_y=480;scene.render.resolution_percentage=100
scene.cycles.samples=20;scene.cycles.use_denoising=False;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
def shot(name,angle,center,dist,fov):
 t=math.radians(angle);c=math.cos(t);s=math.sin(t)
 ray=Vector((forward.x*c-forward.y*s,forward.x*s+forward.y*c,.025)).normalized()
 cam.location=center+ray*dist;cam.rotation_quaternion=(center-cam.location).to_track_quat('-Z','Y')
 cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(fov/2)))
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
distance=ref['full_distance']*.83
for name,ang in [('front',0),('three_quarter',38),('side',90),('rear',180),('other_side',270)]:
 shot(name,ang,full,distance,37)
shot('face',0,face,ref['face_distance'],35)
shot('front_drape_detail',18,full+Vector((0,0,.22)),1.75,42)
shot('pleat_detail',0,full-Vector((0,0,.23)),1.7,38)
shot('back_pallu_detail',172,full+Vector((0,0,.16)),1.85,42)
# Independent actual triangle counts, explicitly neutral-pose only.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def tree(ob):
 e=ob.evaluated_get(dg);mesh=e.to_mesh()
 try:return BVHTree.FromPolygons([e.matrix_world@v.co for v in mesh.vertices],[list(p.vertices) for p in mesh.polygons])
 finally:e.to_mesh_clear()
proxy=next(o for o in col.objects if o.name.startswith('Lakshmi master collision reference'))
shirt=next(o for o in col.objects if o.name.startswith('Lakshmi connected fitted blouse'))
saree=next(o for o in col.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render)
skin=tree(proxy)
adj=[[] for _ in saree.data.vertices]
for edge in saree.data.edges:
 a,b=edge.vertices;adj[a].append(b);adj[b].append(a)
remaining=set(range(len(adj)));components=0
while remaining:
 components+=1;q=[remaining.pop()]
 while q:
  for n in adj[q.pop()]:
   if n in remaining:remaining.remove(n);q.append(n)
from collections import Counter
edge_uses=Counter(tuple(sorted((p.vertices[i],p.vertices[(i+1)%len(p.vertices)]))) for p in saree.data.polygons for i in range(len(p.vertices)))
seam=list(saree.get('visible_tuck_vertex_indices',[]))
shared=sum(edge_uses[tuple(sorted((a,b)))]==2 for a,b in zip(seam,seam[1:]))
report={'welded_tuck_shared_edges':shared,'nonmanifold_edges':sum(v>2 for v in edge_uses.values()),'scope':'Actual frozen retargeted cut2 neutral rig, native 270x480; artist review mandatory, not motion QA',
 'pose_frame':1,'connected_mid_surface_components':components,'vertex_count':len(adj),'quad_faces':len(saree.data.polygons),
 'skin_collision_pairs':{ob.name:len(tree(ob).overlap(skin)) for ob in (shirt,saree)},
 'blouse_saree_overlap_pairs':len(tree(shirt).overlap(tree(saree))),
 'note':'Garment-to-garment overlaps include intentional hidden tuck/underlap; count cannot prove visible clearance.'}
(out/'saree_sheet_qa.json').write_text(json.dumps(report,indent=2)+'\n')
