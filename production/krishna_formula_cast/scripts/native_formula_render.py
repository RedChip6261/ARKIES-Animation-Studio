"""Native Blender Cycles material adapter for the approved Sunforge look.js cel bands.
The exact GLSL remains the primary reference. Blender executes equivalent band terms
and source-derived native style strength; no claim of identical color management or ink hull.
"""
import os
import bpy,math,sys,pathlib,numpy as np,json
from mathutils import Vector
D=pathlib.Path(os.environ.get('ARKIES_FORMULA_WORKDIR',str(pathlib.Path.cwd())));O=D/'formula_final';R=D/'results'
def make_mat(name,shine=.052,angle=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
 def new(t):return n.new(t)
 def assign(ins,v):
  if isinstance(v,bpy.types.NodeSocket):l.new(v,ins)
  else:ins.default_value=v
 def f(op,a,b=0):
  q=new('ShaderNodeMath');q.operation=op;assign(q.inputs[0],a);assign(q.inputs[1],b);return q.outputs[0]
 def vm(op,a,b=None):
  q=new('ShaderNodeVectorMath');q.operation=op;assign(q.inputs[0],a)
  if b is not None:assign(q.inputs[1],b)
  return q.outputs['Value'] if op in ('DOT_PRODUCT','LENGTH','DISTANCE') else q.outputs['Vector']
 def smooth(a,b,x):
  q=new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.clamp=True;assign(q.inputs['Value'],x);q.inputs['From Min'].default_value=a;q.inputs['From Max'].default_value=b;q.inputs['To Min'].default_value=0;q.inputs['To Max'].default_value=1;return q.outputs['Result']
 def mix(a,b,t):return f('ADD',a,f('MULTIPLY',f('SUBTRACT',b,a),t))
 def power(a,b):return f('POWER',f('MAXIMUM',a,0),b)
 def rotate(v):
  c,s=math.cos(angle),math.sin(angle);return tuple(Vector((v[0]*c-v[1]*s,v[0]*s+v[1]*c,v[2])).normalized())
 g=new('ShaderNodeNewGeometry');N=vm('NORMALIZE',g.outputs['Normal']);V=vm('NORMALIZE',g.outputs['Incoming']);light=rotate((-.54,-.63,.72));rim=rotate((.87,.53,.44));a=vm('DOT_PRODUCT',N,light);b=vm('DOT_PRODUCT',N,rim);nv=f('MINIMUM',1,f('MAXIMUM',0,vm('DOT_PRODUCT',N,V)));sep=new('ShaderNodeSeparateXYZ');assign(sep.inputs[0],N);up=sep.outputs['Z'];t=mix(.068,.404,smooth(-.5,.15,a));
 for gain,aa,bb in [(.34,.025,.15),(.17,.47,.73),(.12,.66,1)]:t=f('ADD',t,f('MULTIPLY',gain,smooth(aa,bb,a)))
 h=vm('NORMALIZE',vm('ADD',light,V));sh=power(vm('DOT_PRODUCT',N,h),36)
 shterm=f('MULTIPLY',shine,f('ADD',f('MULTIPLY',.12,sh),f('MULTIPLY',.33,smooth(.38,.47,sh))))
 rimterm=f('MULTIPLY',f('MULTIPLY',f('ADD',.17,f('MULTIPLY',.66,smooth(.53,.66,b))),smooth(.05,.75,b)),power(f('SUBTRACT',1,nv),1.62))
 blue=f('MULTIPLY',f('MAXIMUM',0,up),power(f('SUBTRACT',1,nv),2.2));shadow=f('MULTIPLY',f('ADD',.87,f('MULTIPLY',.5,up)),f('SUBTRACT',1,t))
 col=new('ShaderNodeVertexColor');col.layer_name='ARKIES_sRGB';sep=new('ShaderNodeSeparateColor');sep.mode='RGB';assign(sep.inputs[0],col.outputs['Color']);com=new('ShaderNodeCombineColor');com.mode='RGB'
 for i in range(3):
  c=power(sep.outputs[i],1/2.2)
  if shine<0:assign(com.inputs[i],power(c,2.2));continue
  c=f('MULTIPLY',c,mix([.53,.50,.64][i],[1.089,1.068,1.015][i],t));
  for coef,tr in [([.031,.026,.056][i],shadow),([1,.84,.63][i],shterm),([1,.565,.263][i],rimterm),([.048,.095,.22][i],blue)]:c=f('ADD',c,f('MULTIPLY',coef,tr))
  assign(com.inputs[i],power(c,2.2))
 em=new('ShaderNodeEmission');assign(em.inputs['Color'],com.outputs[0]);out=new('ShaderNodeOutputMaterial');l.new(em.outputs[0],out.inputs['Surface']);return m

def process(role):
 p=O/(role+'_formula_final.blend');bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene;objs=[o for o in s.objects if o.type=='MESH' and not o.hide_render];mats={};angle=math.radians(25)
 for o in objs:
  if not o.data.color_attributes.get('ARKIES_sRGB'):continue
  n=o.name.lower();shine=.052
  if 'hair' in n or 'scalp' in n:shine=.08
  elif 'wardrobe' in n:shine=.023
  elif 'bangles' in n or 'jewel' in n:shine=.35
  elif 'eye,' in n:shine=.11
  elif 'brow' in n:shine=-1 if 'sunforge' in n else .02
  if shine not in mats:mats[shine]=make_mat(f'Sunforge source cel bands • {shine}',shine,angle)
  hidden=o.data.attributes.get('CZ_hidden_old_brow');o.data.materials.clear();o.data.materials.append(mats[shine]);
  if hidden:
   inv=bpy.data.materials.get('Superseded original brow component • hidden');o.data.materials.append(inv);
   hidden_ids=set(o.get('CZ_hidden_brow_polygon_indices',[]));
   for f in o.data.polygons:f.material_index=1 if f.index in hidden_ids else 0
 # Cinematic studio ground and camera; actual 3-D lighting/shadows in Cycles.
 points=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in objs]);lo=points.min(0);hi=points.max(0);height=hi[2]-lo[2]
 for o in list(s.objects):
  if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,lo[2]-.005));floor=bpy.context.object;floor.name='Neutral cinematic ground';mat=bpy.data.materials.new('Warm ground');mat.diffuse_color=(.36,.26,.17,1);floor.data.materials.append(mat)
 bpy.ops.object.light_add(type='AREA',location=(-2.6,-2.9,4.2));l=bpy.context.object;l.data.energy=350;l.data.shape='DISK';l.data.size=2.8;l.rotation_euler=(Vector((0,0,.5))-l.location).to_track_quat('-Z','Y').to_euler()
 s.world=bpy.data.worlds.new('Studio ambience') if not s.world else s.world;s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.25,.18,.11,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.38
 cam=s.camera
 if cam is None:bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=height*1.17;cam.location=(math.sin(angle)*height*2.5,-math.cos(angle)*height*2.5,height*.7);target=Vector((0,0,height*.49));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.device='CPU';s.render.resolution_x=444;s.render.resolution_y=700;s.render.resolution_percentage=100;s.render.film_transparent=False;s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.filepath=str(R/(role+'_native_blender_formula.jpg'));bpy.ops.render.render(write_still=True);s['native_formula_render']='Original look.js band/shine/rim math mapped to native Blender Cycles shader; studio ground and native actor geometry. Reference exact GLSL separate. Review only.';bpy.ops.wm.save_as_mainfile(filepath=str(O/(role+'_native_cel_review.blend')),compress=True);print('rendered native',role,flush=True)
for r in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['family_a']:
 try:process(r)
 except Exception as e:print('ERROR',r,repr(e),flush=True);import traceback;traceback.print_exc()
