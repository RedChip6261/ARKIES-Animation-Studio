"""Actual Blender-native, low-resolution garment motion diagnostic.

Loads previously staged approved Lakshmi actor. Authors local bone action and
controlled pose-space fabric motion, not episode JS point-cache animation.
No dialogue, no hand-prop contact claim; static design and full episode gates
remain separate. Usage: blender -b <staged.blend> -P this.py -- OUT CAMERA [mode]
mode=probe (audit all native frames + diagnostic stills), render (full preview)
"""
import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from true_saree import bound_clearance
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
ref=json.loads(Path(args[1]).read_text());mode=args[2] if len(args)>2 else 'probe'
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
rig=next(o for o in col.objects if o.type=='ARMATURE')
body=next(o for o in col.objects if o.name.startswith('Lakshmi unique'))
proxy=next(o for o in col.objects if o.name.startswith('Lakshmi master collision reference'))
shirt=next(o for o in col.objects if o.name.startswith('Lakshmi connected fitted blouse'))
saree=next(o for o in col.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render)
bound_clearance(saree,.020)
poses={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
rig.animation_data_clear()
for b in rig.pose.bones:
 b.rotation_mode='QUATERNION';b.matrix_basis=poses[b.name]
for ob in (body,proxy):
 if ob.data.shape_keys:
  ob.data.shape_keys.animation_data_clear()
  for k in ob.data.shape_keys.key_blocks:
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
full=Vector(ref['full_target']);forward=Vector(ref['forward']).normalized();forward.z=0;forward.normalize()
up=Vector((0,0,1));left=up.cross(forward).normalized()
basepose={p.name:p.matrix_basis.copy() for p in rig.pose.bones}
baseworld={p.name:p.matrix.copy() for p in rig.pose.bones}
basehead={p.name:p.head.copy() for p in rig.pose.bones}
basetail={p.name:p.tail.copy() for p in rig.pose.bones}
ankles={s:basehead[s+'-foot'].copy() for s in ['l','r']}
basepelvis=basehead['pelvis'].copy()
# camera and neutral physical floor
cam=scene.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.37,.43,.53,1);bg.inputs[1].default_value=.35
def material(name,c):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1.);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.8;return m
def area(name,loc,target,power,color,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
area('Diagnostic soft key',full+Vector((-2.4,-3.2,3.0)),full,470,(1,.86,.72),2.8)
area('Diagnostic cool fill',full+Vector((2.8,-2.,1.7)),full,220,(.78,.88,1),3)
area('Diagnostic neutral rim',full+Vector((.1,2.5,2.1)),full,160,(1,.90,.77),2)
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();lo=min((ev.matrix_world@v.co).z for v in me.vertices);ev.to_mesh_clear()
bpy.ops.mesh.primitive_plane_add(size=10,location=(full.x,full.y,lo-.008))
floor=bpy.context.object;floor.name='Native diagnostic ground';floor.data.materials.append(material('Neutral QA floor',(.26,.29,.34)))
# Cloth-only diagnostic bench: visible support, independent from episode set.
# Root moves back before lowering. Adjust seat height from actual pelvis offset.
seat_center=basepelvis-forward*.35;seat_top=.465+lo
wood=material('Diagnostic aged timber',(.18,.105,.055))
def stool_piece(name,where,dim):
 bpy.ops.mesh.primitive_cube_add(size=1,location=where);o=bpy.context.object;o.name=name;o.dimensions=dim;o.rotation_euler.z=math.atan2(forward.y,forward.x)-math.pi/2;o.data.materials.append(wood)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);b=o.modifiers.new('Rounded diagnostic timber','BEVEL');b.width=.009;b.segments=2;return o
stool=stool_piece('Diagnostic seat support',Vector((seat_center.x,seat_center.y,seat_top-.03)),(.45,.30,.06))
for i,x in enumerate([-.16,.16]):
 for j,y in enumerate([-.10,.10]):
  p=seat_center+left*x+forward*y;p.z=lo+(seat_top-lo-.06)/2
  stool_piece(f'Diagnostic stool leg {i}{j}',p,(.05,.05,seat_top-lo-.06))
def smooth(a,b,x):
 k=max(0,min(1,(x-a)/(b-a)));return k*k*(3-2*k)
def pulse(f,a,b,c):return smooth(a,b,f)*(1-smooth(b,c,f))
def spin_bone(name,axis,angle):
 if abs(angle)<1e-8:return
 p=rig.pose.bones[name];local=baseworld[name].to_quaternion().inverted()@axis
 p.rotation_quaternion=p.rotation_quaternion@Quaternion(local,angle)
def aim(name,target):
 p=rig.pose.bones[name];h=p.head.copy();cur=(p.tail-h).normalized();des=(target-h).normalized()
 q=cur.rotation_difference(des);p.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@p.matrix
 bpy.context.view_layer.update()
def place_legs():
 # Native two-bone geometric IK, ankle locations from the verified pose.
 for side in ('l','r'):
  thigh=rig.pose.bones[side+'-thigh'];shin=rig.pose.bones[side+'-shin'];foot=rig.pose.bones[side+'-foot']
  H=thigh.head.copy();A=ankles[side];l1=(basetail[side+'-thigh']-basehead[side+'-thigh']).length;l2=(basetail[side+'-shin']-basehead[side+'-shin']).length
  ray=A-H;dist=max(.001,min(ray.length,l1+l2-.0002));axis=ray.normalized()
  a=(l1*l1-l2*l2+dist*dist)/(2*dist);h=math.sqrt(max(0,l1*l1-a*a));bend=forward-axis*forward.dot(axis);bend.normalize()
  K=H+axis*a+bend*h
  aim(side+'-thigh',K);aim(side+'-shin',A)
  orient=baseworld[side+'-foot'].copy();orient.translation=foot.head;foot.matrix=orient
  bpy.context.view_layer.update()
# Produce original, restrained acting with authored Blender bone transforms
# at every native frame. No JS-driven pose cache drives this diagnostic.
N=156;standN=120;scene.frame_start=1;scene.frame_end=N;scene.render.fps=24
pose_audit=[]
# Pose authoring does not need the Cycles skin/cloth evaluation after each
# bone change. Temporarily hide all non-rig objects and restore them before
# the actual evaluated-geometry audit/render.
hidden={o.name:o.hide_viewport for o in scene.objects}
for o in scene.objects:
 if o!=rig:o.hide_viewport=True
bpy.context.view_layer.update()
animated={'pelvis','spine-4','spine-3','spine-2','spine-1','neck','head','l-upper_arm','l-forearm','r-upper_arm','r-forearm','l-thigh','l-shin','l-foot','r-thigh','r-shin','r-foot'}
for f in range(1,N+1):
 scene.frame_set(f)
 for p in rig.pose.bones:p.matrix_basis=basepose[p.name]
 bpy.context.view_layer.update()
 reach=pulse(f,16,44,68);turn=pulse(f,70,91,108);sit=smooth(120,154,f)
 guard=smooth(16,22,f)*(1-smooth(44,68,f));breath=pulse(f,108,114,120)
 # measured hips shift backwards and lower to the stool, feet held steady
 if sit>0:
  p=rig.pose.bones['pelvis'];m=p.matrix.copy();m.translation += -forward*.275*sit+up*(-.275*sit);p.matrix=m;bpy.context.view_layer.update()
  place_legs()
 # upper body responds in several joints, not only a global rigid rotation.
 for name,scale in [('spine-4',.24),('spine-3',.29),('spine-2',.28),('spine-1',.19)]:
  spin_bone(name,left,math.radians((11*reach+9*math.sin(math.pi*sit)+2*sit+.8*breath)*scale))
  spin_bone(name,up,math.radians(17*turn*scale))
 spin_bone('neck',left,math.radians(-3.5*reach-2*sit));spin_bone('head',up,math.radians(5*turn))
 # modest reach and bend. Arms remain clear of chest and never claim a grip.
 spin_bone('l-upper_arm',forward,math.radians(7*reach));spin_bone('l-upper_arm',-left,math.radians(21*reach+13*sit))
 spin_bone('l-forearm',-left,math.radians(27*reach+26*sit));spin_bone('r-upper_arm',-forward,math.radians(4*guard+3*turn+4*sit))
 spin_bone('r-upper_arm',-left,math.radians(10*sit));spin_bone('r-forearm',-left,math.radians(22*sit))
 for p in rig.pose.bones:
  if p.name not in animated:continue
  p.keyframe_insert('location',frame=f,group=p.name);p.keyframe_insert('rotation_quaternion',frame=f,group=p.name)
 pose_audit.append({'frame':f,'reach':reach,'turn':turn,'seat':sit,'ankle_drift_m':{s:(rig.pose.bones[s+'-foot'].head-ankles[s]).length for s in ('l','r')}})
 if f%24==0:print('AUTHORED',f,flush=True)
for o in scene.objects:o.hide_viewport=hidden[o.name]
scene.frame_set(1);bpy.context.view_layer.update()
# Add restrained, actual native cloth-pose keys for the free rear hanging
# part of the approved pallu. Does not replace geometry or alter the border.
# Secondary response is small, with lag and explicitly pinned shoulder/tuck.
nu=int(saree['cloth_cross_width_samples']);wrap=int(saree['wrap_rows']);last=int(saree['cloth_length_samples'])
if saree.data.shape_keys is None:saree.shape_key_add(name='Basis')
sway=saree.shape_key_add(name='Pallu small native lateral sway')
hang=saree.shape_key_add(name='Pallu small native bend response')
for i,(v,ks,kh) in enumerate(zip(saree.data.vertices,sway.data,hang.data)):
 j=i//nu
 if j<wrap:continue
 t=(j-wrap)/max(1,last-wrap-1);w=smooth(.64,.98,t)
 if w<=0:continue
 ks.co=v.co+Vector((.017*w,0,-.002*w))
 kh.co=v.co+Vector((0,.015*w,.004*w))
for f in range(1,N+1):
 sway.value=.55*pulse(f,74,94,110);hang.value=.65*pulse(f,19,48,71)+.30*smooth(123,156,f)
 sway.keyframe_insert('value',frame=f);hang.keyframe_insert('value',frame=f)
scene.frame_set(1);bpy.context.view_layer.update();print('NATIVE ACTION READY',flush=True)
rig.animation_data.action.name='Native diagnostic | elderly reach turn seat'
scene.render.resolution_x=270;scene.render.resolution_y=480;scene.render.resolution_percentage=100
scene.cycles.samples=6;scene.cycles.use_denoising=False;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
def set_camera(angle,dist=None):
 t=math.radians(angle);c=math.cos(t);s=math.sin(t)
 ray=Vector((forward.x*c-forward.y*s,forward.x*s+forward.y*c,.025)).normalized()
 target=full-forward*.03;target.z=.78
 cam.location=target+ray*(dist or ref['full_distance']*.86);cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
 cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(37/2)))
def mesh_info(ob,dg):
 e=ob.evaluated_get(dg);m=e.to_mesh()
 try:
  v=[e.matrix_world@x.co for x in m.vertices];p=[tuple(f.vertices) for f in m.polygons]
  return v,p,BVHTree.FromPolygons(v,p)
 finally:e.to_mesh_clear()
rows=[];prev=None
audit_end=standN if mode=='standing' else N
for f in range(1,audit_end+1):
 scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 sv,sf,st=mesh_info(saree,dg);bv,bf,bt=mesh_info(proxy,dg);vv,vf,vt=mesh_info(shirt,dg)
 edge_max=max((sv[a]-sv[b]).length for face in sf for a,b in zip(face,face[1:]+face[:1]))
 delta=max((v-p).length for v,p in zip(sv,prev)) if prev is not None else 0;prev=sv
 ss=len(st.overlap(bt));bs=len(vt.overlap(bt));cb=len(st.overlap(vt))
 se=float(saree.data.shape_keys.key_blocks.get('Sitting • posed lap and hem').value) if saree.data.shape_keys.key_blocks.get('Sitting • posed lap and hem') else 0
 rows.append({**pose_audit[f-1],'saree_skin_overlap_pairs':ss,'blouse_skin_overlap_pairs':bs,'blouse_saree_overlap_pairs':cb,'max_surface_edge_m':edge_max,'max_frame_surface_motion_m':delta,'seat_shape_value':se,'cloth_z_min':min(v.z for v in sv),'cloth_z_max':max(v.z for v in sv)})
 if f%24==0:print('AUDIT',f,ss,bs,cb,round(edge_max,3),round(se,3),flush=True)
report={'scope':'Blender native authored bone and pallu shape-key action, native frames 24fps, diagnostics only; contacts are BVH pairs, hidden tuck intersections not automatically visible errors.',
 'frames':audit_end,'authored_frames':N,'fps':24,'skin_saree_max_pairs':max(x['saree_skin_overlap_pairs'] for x in rows),'skin_blouse_max_pairs':max(x['blouse_skin_overlap_pairs'] for x in rows),'blouse_saree_max_pairs':max(x['blouse_saree_overlap_pairs'] for x in rows),'max_edge_m':max(x['max_surface_edge_m'] for x in rows),'max_one_frame_motion_m':max(x['max_frame_surface_motion_m'] for x in rows),'max_ankle_drift_m':max(max(x['ankle_drift_m'].values()) for x in rows),'rows':rows}
(out/'cloth_motion_audit.json').write_text(json.dumps(report,indent=2)+'\n')
# Store authored native action as editable scene before rendering.
scene.frame_set(1);set_camera(30);bpy.ops.wm.save_as_mainfile(filepath=str(out/'Motion_Diagnostic.blend'),compress=True)
shots=[1,22,26,44,68,91,108,120] if mode=='standing' else [1,44,68,91,120,136,149,156]
for angle,name in [(28,'three_quarter'),(270,'side')]:
 set_camera(angle)
 directory=out/name;directory.mkdir(exist_ok=True)
 for f in (range(1,N+1) if mode=='render' else shots):
  scene.frame_set(f);scene.render.filepath=str(directory/f'{f:04d}.png');bpy.ops.render.render(write_still=True)
