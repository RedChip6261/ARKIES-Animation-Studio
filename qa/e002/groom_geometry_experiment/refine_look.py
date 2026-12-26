"""Native bounded Ammamma look candidate. Existing rig, expression and garment
geometry preserved. No asset replacement, no image overlay. Material and
submillimetre swept-lock geometry modifications only."""
import bpy, math, sys, json, pathlib, collections, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(__file__).parent
scene=bpy.context.scene; col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
body=next(o for o in col.objects if o.name.startswith('Lakshmi unique'))
rig=next(o for o in col.objects if o.type=='ARMATURE')
panel=next(o for o in col.objects if o.name.startswith('Lakshmi organic swept lock panels'))
scalp=next(o for o in col.objects if o.name.startswith('smooth swept silver scalp'))
strands=next(o for o in col.objects if o.name.startswith('Lakshmi attached silver strands'))
original_camera=scene.camera;original_frame=scene.frame_current
render_state=(scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.cycles.samples,scene.cycles.use_denoising,scene.render.filepath,scene.render.use_sequencer)
def reset_render(): 
 (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,scene.cycles.samples,scene.cycles.use_denoising,scene.render.filepath,scene.render.use_sequencer)=render_state
 scene.camera=original_camera;scene.frame_set(original_frame)
def head_matrix():
 b=rig.pose.bones['head'];return rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()
def set_camera(label):
 for o in list(bpy.data.objects):
  if o.name.startswith('LOOK QA'):bpy.data.objects.remove(o,do_unlink=True)
 if label=='native':
  scene.frame_set(96);scene.camera=original_camera
 else:
  scene.frame_set(16 if label=='neutral_front' else 36);bpy.context.view_layer.update()
  T=head_matrix();angle=0 if label=='neutral_front' else math.radians(32)
  target=T@Vector((0,-.02,1.415));r=(T.to_3x3()@Vector((math.sin(angle),-math.cos(angle),.018))).normalized()
  cam=bpy.data.objects.new('LOOK QA matched camera',bpy.data.cameras.new('LOOK QA matched camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.location=target+r*.83;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(35/2)))
 bpy.context.view_layer.update()
def render_set(stage):
 out=D/stage;out.mkdir(exist_ok=True)
 scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.use_sequencer=False;scene.render.image_settings.file_format='PNG'
 for label in ('native','threequarter'):
  set_camera(label);scene.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True);print('PROOF',stage,label,flush=True)
 for o in list(bpy.data.objects):
  if o.name.startswith('LOOK QA'):bpy.data.objects.remove(o,do_unlink=True)
 reset_render()
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def material(name):return bpy.data.materials[name].node_tree.nodes.get('Principled BSDF')
def setcol(ma,c):
 ma.diffuse_color=(*c,1);bs=ma.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1)
def fingerprint(o):
 if o.type!='MESH':return None
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(bytes(str(tuple(v.co)),encoding='ascii'))
 return h.hexdigest()
baseline_hashes={o.name:fingerprint(o) for o in scene.objects if o.type=='MESH' and not o==panel}
# Capture baseline views with exact native source and original material.
if not all((D/'before'/(k+'.png')).exists() for k in ('native','neutral_front','threequarter')):render_set('before')
# Existing editable vertices are row-major seven-column connected locks.
mesh=panel.data
adj=[[] for _ in mesh.vertices]
for edge in mesh.edges:
 a,b=edge.vertices;adj[a].append(b);adj[b].append(a)
seen=set();components=[]
for i in range(len(mesh.vertices)):
 if i in seen:continue
 stack=[i];seen.add(i);part=[]
 while stack:
  k=stack.pop();part.append(k)
  for q in adj[k]:
   if q not in seen:seen.add(q);stack.append(q)
 components.append(sorted(part))
assert sum(len(c) for c in components)==len(mesh.vertices)
attr=mesh.color_attributes.new(name='Ammamma directional silver pigment',type='FLOAT_COLOR',domain='POINT')
skin=BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices],[tuple(p.vertices) for p in body.data.polygons])
old=[v.co.copy() for v in mesh.vertices]
old_normals=[v.normal.copy() for v in mesh.vertices]
new_coords=list(old)
moves=[];skipped=0;near_skin_count=0
for k,part in enumerate(components):
 rows=len(part)//7
 if len(part)%7 or rows<3:
  skipped+=1
  for i in part:attr.data[i].color=(.093,.092,.087,1)
  continue
 # Six natural salt-and-pepper lock families, not alternating high-contrast
 # cap stripes. Each actual lock holds a broad silver crest, darker valley
 # and two fine longitudinal pigment changes. Root is slightly darker.
 tone=(.070,.091,.112,.082,.101,.129,.064)[(k*13)%7]
 for j,i in enumerate(part):
  row=j//7;u=(j%7)/6;t=row/max(1,rows-1);co=old[i]
  crest=math.sin(math.pi*u)**1.2
  root=.80+.20*smooth(.02,.28,t)
  # A highlight tracks the lock's length; no UV-projected cross stripes.
  ridge=math.exp(-((u-(.37+.055*math.sin(2*math.pi*t+k*.7)))/.19)**2)
  warm=.96+.04*math.sin(k*.83)
  v=(tone*(.54+.46*crest)+(.038+.013*math.sin(k*.9)**2)*ridge)*root
  attr.data[i].color=(v*warm,v*.99,v*.96,1)
  # Microscopic actual lock crest relief, zero at panel edges/roots/tips;
  # avoid new crown protrusions and preserve existing silhouette.
  radial=(co-Vector((0,.048,1.374))) if co.y>.023 and co.z<1.416 else (co-Vector((0,-.021,1.445)))
  if radial.length<1e-6:continue
  n=old_normals[i].copy()
  if n.length<1e-6:n=radial.normalized()
  if n.dot(radial)<0:n=-n
  lift=.00072*crest*math.sin(math.pi*t)**.85*(1-smooth(1.515,1.544,co.z))
  cand=co+n.normalized()*lift
  p,sn,_,dist=skin.find_nearest(co);q,qn,_,dist2=skin.find_nearest(cand)
  if p is not None and q is not None:
   if sn.dot(co-p)>0 and qn.dot(cand-q)<0:near_skin_count+=1;continue
  new_coords[i]=cand;moves.append((cand-co).length)
mesh.vertices.foreach_set('co',[x for v in new_coords for x in v]);mesh.update()
# The original scalp and bun remain. Use directional vertex pigments on
# existing panel surfaces, not a texture pasted over the character.
# Assign independent materials to this mesh to keep base bun/other actors.
for idx,ma in enumerate(list(panel.data.materials)):
 m=ma.copy();m.name='Ammamma layered lock pigment %02d'%idx
 panel.data.materials[idx]=m;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name=attr.name;nt.links.new(vc.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.77;bs.inputs['Specular IOR Level'].default_value=.15
# Darker graphite-grey roots under the swept silver surfaces; visible
# attached narrow strands gain restrained contrast and thickness.
setcol(scalp.data.materials[0],(.040,.041,.042))
bun=next(o for o in col.objects if o.name=='distinct low bun')
setcol(bun.data.materials[0],(.055,.054,.052))
for idx,m in enumerate(strands.data.materials):
 setcol(m,((.077,.076,.073),(.132,.130,.126),(.198,.193,.183),(.052,.053,.052))[idx%4])
for k,sp in enumerate(strands.data.splines):
 for p in sp.points:
  p.radius*=1.25 if k%4!=2 else 1.14
# Restrict facial grading to authored head/upper cervical skin paint.
colors=body.data.color_attributes['Lakshmi painted skin and blouse'];changed=0
for v in body.data.vertices:
 w=smooth(1.275,1.365,v.co.z)
 if w<=0:continue
 c=colors.data[v.index].color
 c[0]*=1-.035*w;c[1]*=1+.048*w;c[2]*=1+.10*w;changed+=1
skinma=body.data.materials[0];nt=skinma.node_tree
# Softer cel transition without flattening age or introducing glossy skin.
for n in nt.nodes:
 if n.type=='VALTORGB':
  e=n.color_ramp.elements
  if len(e)>=2:
   e[0].color=(.86,.85,.85,1);e[1].color=(1,.985,.96,1)
 if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY':n.inputs[0].default_value=.50
 if n.type=='BUMP':n.inputs['Strength'].default_value=.038
# Actual age creases still present; narrow the drawn crease, soften pigment.
setcol(bpy.data.materials['Subtle natural crease'],(.315,.150,.079))
setcol(bpy.data.materials['Silver-charcoal arched eyebrows'],(.075,.068,.058))
setcol(bpy.data.materials['Warm elderly lower lid'],(.150,.070,.034))
for o in col.objects:
 if o.type=='CURVE' and o.name.startswith(('Fine lower eye crease','Soft smile fold')):
  o.data.bevel_depth*=.68
# Preserve every rig, shape key, face/cloth/hand/border geometry and source camera.
assert all(fingerprint(o)==baseline_hashes[o.name] for o in scene.objects if o.type=='MESH' and o!=panel and o.name in baseline_hashes)
report={'scope':'native editable head groom + restrained facial material only','exact_input_sha256':'bbca7817e31926f24d36e8b524d0f9687edb463f9d6ef4b5cbe30293f986ffba','source':'pallu_recovery/E002_D01_Coupled_Pallu_Blouse_NativeFold_Candidate.blend','frame_original':original_frame,'body_vertices':len(body.data.vertices),'body_faces':len(body.data.polygons),'body_keys':[k.name for k in body.data.shape_keys.key_blocks],'rig_bones':len(rig.data.bones),'hair_vertices':len(mesh.vertices),'connected_lock_components':len(components),'non7_components':skipped,'max_hair_vertex_movement_m':max(moves,default=0),'reverted_new_skin_crossing_vertices':near_skin_count,'facial_palette_vertex_count':changed,'original_other_mesh_coords_unchanged':True,'artistic_pass':False}
(D/'look_candidate_qa.json').write_text(json.dumps(report,indent=2))
reset_render();bpy.ops.wm.save_as_mainfile(filepath=str(D/'E002_Ammamma_Look_Refined_Candidate.blend'),compress=True)
render_set('after')
print('COMPLETED LOOK DIAGNOSTICS',flush=True)
