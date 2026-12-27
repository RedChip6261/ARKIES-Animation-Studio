"""Construct editable Blender native quad meshes, material nodes & actual skeleton from generated role packet.
No modification of approved project scenes. Nearest-bone skin is a review binding, not motion-approved."""
import bpy,math,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np
ROOT=Path(__file__).parent
roles=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['dronavarma']
def srgb(c):return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def make_mat(name,k):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');vc=m.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='ARKIESTint';m.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value={0:.83,1:.58,2:.29,3:.50,4:.64}.get(k,.7)
 if k==2:bs.inputs['Metallic'].default_value=.64
 if k==1:bs.inputs['Subsurface Weight'].default_value=.03
 return m
def build(role):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 out=ROOT/'out'/role;data=np.load(out/'geometry.npz')
 meta=json.loads(str(data['meta']));j={k:np.array(v,float)for k,v in json.loads(str(data['joints'])).items()}
 mats={k:make_mat('ARKIES '+n,k) for k,n in enumerate(['fabric','skin','metal','iris and features','groom'])}
 # Actual deform skeleton including 30 articulated fingers.
 armdata=bpy.data.armatures.new(role+' organic rig');arm=bpy.data.objects.new(role+' organic rig',armdata);bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 p=j['pelvis'];neck=j['neck'];head=j['head'];spine=p+(neck-p)*.45;chest=p+(neck-p)*.78
 defs=[]
 def bone(n,h,t,parent=None):
  h=np.array(h);t=np.array(t)
  if np.linalg.norm(t-h)<.003:t=h+[0,0,.008]
  b=armdata.edit_bones.new(n);b.head=h;b.tail=t
  if parent:b.parent=armdata.edit_bones[parent]
  defs.append((n,h,t));return b
 bone('pelvis',p,spine);bone('spine',spine,chest,'pelvis');bone('chest',chest,neck,'spine');bone('neck',neck,head,'chest');bone('head',head,head+np.array([0,0,.16]),'neck')
 for side in ['l','r']:
  sh,el,wr,pa=[j[side+'-'+s]for s in ['shoulder','elbow','hand','hand-2']]
  bone(side+'-clavicle',neck,sh,'chest');bone(side+'-upperarm',sh,el,side+'-clavicle');bone(side+'-forearm',el,wr,side+'-upperarm');bone(side+'-palm',wr,pa,side+'-forearm')
  for digit in range(1,6):
   for no in range(1,4):
    n=f'{side}-finger-{digit}-{no}';bone(n,j[n],j[f'{side}-finger-{digit}-{no+1}'],side+'-palm' if no==1 else f'{side}-finger-{digit}-{no-1}')
  hp,kn,an,ft=[j[side+'-'+s]for s in ['upper-leg','knee','ankle','foot-2']]
  bone(side+'-thigh',hp,kn,'pelvis');bone(side+'-shin',kn,an,side+'-thigh');bone(side+'-foot',an,ft,side+'-shin')
 bpy.ops.object.mode_set(mode='OBJECT');arm.show_in_front=True;arm.hide_render=True
 names=[x[0]for x in defs];a=np.array([x[1]for x in defs]);b=np.array([x[2]for x in defs]);d=b-a
 def weight_obj(obj,p,bind):
  if bind=='head':
   vg=obj.vertex_groups.new(name='head');vg.add(list(range(len(p))),1,'REPLACE')
  else:
   # distance-to-segment weights in native humanoid rest pose; limit garment to relevant bones.
   keep=[i for i,n in enumerate(names)if bind=='body' or (bind=='torso' and ('finger' not in n and not n.endswith('thigh')and not n.endswith('shin')and not n.endswith('foot'))) or (bind=='hips'and n in ['pelvis','spine','l-thigh','r-thigh']) or (bind.endswith('thigh')and n in ['pelvis',bind,bind[0]+'-shin']) or (bind.endswith('upperarm')and n in [bind,bind[0]+'-forearm',bind[0]+'-clavicle'])]
   if not keep:keep=[0]
   dd=[];pts=p[:,None,:]-a[keep][None,:,:];axis=d[keep];u=np.clip(np.sum(pts*axis[None,:,:],axis=-1)/np.sum(axis*axis,axis=-1),0,1)
   dist=np.linalg.norm(pts-u[:,:,None]*axis[None,:,:],axis=-1)
   idx=np.argsort(dist,axis=1)[:,:min(3,len(keep))];D=np.take_along_axis(dist,idx,axis=1);W=1/(D+.007)**4;W/=W.sum(1)[:,None]
   for k,i in enumerate(keep):
    r,c=np.where(idx==k)
    if len(r)==0:continue
    vg=obj.vertex_groups.new(name=names[i]);w=W[r,c]
    for vi,x in zip(r,w):vg.add([int(vi)],float(x),'REPLACE')
  mod=obj.modifiers.new('Native rest-review skin binding','ARMATURE');mod.object=arm;obj.parent=arm
 QA={'role':role,'native_vertices':0,'native_quad_faces':0,'native_triangle_faces':0,'native_sections':len(meta),'bones':len(defs),'render_style':'user approved existing C++ renderer evaluated input matches generated native vertices; no motion approval','objects':[]}
 for name,i,k,bind in meta:
  p=data[f'p{i}'];f=data[f'f{i}'];color=data[f'c{i}'];assert np.isfinite(p).all()and np.isfinite(color).all()and np.all(f>=0)and np.all(f<len(p))
  me=bpy.data.meshes.new(name);me.from_pydata(p.tolist(),[],f.tolist());me.update();obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj);me.materials.append(mats[k]);vc=me.color_attributes.new(name='ARKIESTint',type='FLOAT_COLOR',domain='POINT')
  rgba=np.column_stack([srgb(color),np.ones(len(color))]).astype('f');vc.data.foreach_set('color',rgba.ravel());me.color_attributes.active_color=vc
  for poly in me.polygons:poly.use_smooth=True
  weight_obj(obj,p,bind)
  qcount=sum(len(poly.vertices)==4 for poly in me.polygons);tcount=sum(len(poly.vertices)==3 for poly in me.polygons)
  QA['native_vertices']+=len(me.vertices);QA['native_quad_faces']+=qcount;QA['native_triangle_faces']+=tcount
  QA['objects'].append({'name':name,'bind':bind,'vertices':len(p),'faces':len(f),'quad':qcount,'tri':tcount})
 # Native file opens ready for comparison and actual workbench vertex-color inspect.
 scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=500;scene.render.resolution_y=720;scene.render.resolution_percentage=100
 st=scene.display.shading;st.color_type='VERTEX';st.light='STUDIO';st.studiolight_rotate_z=.3;st.show_cavity=True;st.cavity_type='BOTH';st.background_type='WORLD';scene.world=bpy.data.worlds.new('ARKIES Review World');scene.world.color=(.13,.13,.13)
 scene.view_settings.view_transform='Standard'
 H=max(float(data[f'p{i}'][:,2].max())for _,i,_,_ in meta)
 cd=bpy.data.cameras.new('Native review camera');cam=bpy.data.objects.new('Native review camera',cd);scene.collection.objects.link(cam);cd.type='ORTHO';cd.ortho_scale=H*1.13;cam.location=(2.8,-4.0,H*.51);cam.rotation_euler=(Vector((0,0,H*.51))-cam.location).to_track_quat('-Z','Y').to_euler();scene.camera=cam
 bpy.context.view_layer.update()
 # Verify loaded geometry and an actual deform evaluation on a single bounded forearm swing.
 body=next(o for o in scene.objects if o.name.startswith('Connected CC0 body'))
 dg=bpy.context.evaluated_depsgraph_get();base_eval=np.array([v.co for v in body.evaluated_get(dg).data.vertices]);delta=np.max(np.linalg.norm(base_eval-np.array([v.co for v in body.data.vertices]),axis=1));QA['native_rest_geom_max_deviation_m']=float(delta)
 pb=arm.pose.bones.get('r-forearm');pb.rotation_mode='XYZ';pb.rotation_euler.x=.15;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();new=np.array([v.co for v in body.evaluated_get(dg).data.vertices]);disp=np.linalg.norm(new-base_eval,axis=1);QA['native_forearm_test']={'angle_rad':.15,'max_movement_m':float(disp.max()),'moved_vertices':int((disp>.0001).sum()),'visual_motion_not_reviewed':True}
 pb.rotation_euler.x=0;bpy.context.view_layer.update()
 scene['review_state']='PROPOSED native character design; motion, cloth and user approval incomplete';scene['source_role']=role
 # Hide rig & no selected objects in camera viewport
 arm.hide_set(True)
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(role+'_Native_Review.blend')),compress=True)
 if role=='dronavarma':
  scene.render.filepath=str(out/'native_blender_preview.png')
  bpy.ops.render.render(write_still=True)
 (out/'native_qa.json').write_text(json.dumps(QA,indent=2,ensure_ascii=False));print('NATIVE_OK',role,QA['native_vertices'],QA['native_quad_faces'],QA['bones'],QA['native_forearm_test'],flush=True)
for role in roles:build(role)
