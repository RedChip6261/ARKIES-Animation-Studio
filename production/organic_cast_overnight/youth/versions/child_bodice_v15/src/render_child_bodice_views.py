"""Free CPU Blender Cycles native cel-shaded character review renderer.
Opens the exact saved source per role, never overwrites it. Real editable
materials/lighting recipe; no image synthesis or geometry substitution.
Actual C++ four-view source sheets remain separate. Output PNGs are review
candidates, not approval. OIDN is deliberately disabled on this Blender
build; deterministic rendering uses sufficient ray samples.
Run: blender -b --factory-startup --disable-autoexec -t 2 -P src/render_native_cel_portraits.py -- ROLE [ROLE ...]
Environment CAST_NATIVE_ROOT may select another validated native candidate root.
"""
import bpy,math,sys,json,hashlib,os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
source_dir=Path(os.environ.get('CAST_NATIVE_ROOT',str(root/'output')))
dest=Path(os.environ.get('CAST_CEL_OUT',str(root/'delivery'/'native_cel')));dest.mkdir(parents=True,exist_ok=True)
roles=sys.argv[sys.argv.index('--')+1:];results=[]
for role in roles:
 o=source_dir/role;p=o/(role+'_studio_review.blend')
 if not p.exists() and os.environ.get('CAST_ALLOW_CANDIDATE','')=='1':p=o/(role+'_candidate.blend')
 raw_hash=hashlib.sha256(p.read_bytes()).hexdigest()
 rec=json.load(open(o/'native.json'));height=rec['design']['height']
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 scene=bpy.context.scene
 for ob in bpy.data.objects:
  if ob.type=='ARMATURE':
   if ob.animation_data:ob.animation_data.action=None
   for b in ob.pose.bones:b.rotation_mode='XYZ';b.rotation_euler=(0,0,0)
  if ob.type=='MESH' and ob.data.shape_keys:
   for k in ob.data.shape_keys.key_blocks:
    if k.name!='Basis':k.value=0
 bpy.context.view_layer.update()
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=96;scene.cycles.use_denoising=False
 scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.024;scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=1;scene.cycles.seed=104
 scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.16
 world=bpy.data.worlds.new('ARKIES native review charcoal');world.use_nodes=True
 world.node_tree.nodes['Background'].inputs[0].default_value=(.095,.13,.18,1);world.node_tree.nodes['Background'].inputs[1].default_value=.32;scene.world=world
 nmat=0
 for m in bpy.data.materials:
  if not m.use_nodes or 'ARKIES' not in m.name:continue
  n=m.node_tree.nodes;l=m.node_tree.links;n.clear();nmat+=1
  v=n.new('ShaderNodeVertexColor');v.layer_name='ARKIES_tint';v.location=(-450,120)
  t=n.new('ShaderNodeBsdfToon');t.component='DIFFUSE';t.location=(-180,160);t.inputs['Size'].default_value=.48;t.inputs['Smooth'].default_value=.09;l.new(v.outputs['Color'],t.inputs['Color'])
  d=n.new('ShaderNodeBsdfDiffuse');d.location=(-180,-50);d.inputs['Roughness'].default_value=.25;l.new(v.outputs['Color'],d.inputs['Color'])
  mix=n.new('ShaderNodeMixShader');mix.location=(90,140);mix.inputs[0].default_value=.26;l.new(t.outputs[0],mix.inputs[1]);l.new(d.outputs[0],mix.inputs[2])
  out=n.new('ShaderNodeOutputMaterial');out.location=(310,140);l.new(mix.outputs[0],out.inputs['Surface'])
 assert nmat>=1
 def area(name,loc,energy,size,col):
  data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size;data.color=col;ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob)
  s=height/1.80;ob.location=Vector(loc)*s;ob.rotation_euler=(Vector((0,0,height*.53))-ob.location).to_track_quat('-Z','Y').to_euler();data.energy*=s*s;data.size*=s
 area('Warm cinematic side key',(-2.8,-3.8,4.2),300,2.6,(1.,.83,.65));area('Soft neutral face fill',(2.5,-3.0,2.7),160,3.2,(.72,.84,1.));area('Subtle rim',(.9,2.1,3.6),235,2.4,(1.,.65,.41))
 scene.render.use_freestyle=True
 fs=bpy.context.view_layer.freestyle_settings;ls=fs.linesets[0]
 # Keep only true exterior contour to avoid scratch-like internal triangle
 # edges of layered face/garment components. Face detail comes from source
 # geometry and material colors, not drawn-over invented facial parts.
 ls.select_silhouette=False;ls.select_external_contour=True;ls.edge_type_combination='OR';ls.select_border=False;ls.select_crease=False;ls.select_edge_mark=False;ls.select_material_boundary=False;ls.select_ridge_valley=False;ls.select_suggestive_contour=False
 ls.linestyle.color=(.055,.040,.033);ls.linestyle.thickness=.80
 bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
 views=[('body_front',0,height*.52,height*1.18,540,800),('body_3quarter',27,height*.52,height*1.18,540,800),('body_profile',90,height*.52,height*1.18,540,800)]
 if os.environ.get('CAST_CEL_BODY_ONLY','')=='1':views=views[:1]
 if os.environ.get('CAST_CEL_FACE_ONLY','')=='1':views=views[-1:]
 rendered=[]
 for name,angle,z,scale,w,h in views:
  if name=='face_front':
   # Portrait-specific soft lighting motivated by head scale and eyeline.
   # Preserve real source geometry; reduce harsh overhead chin/nose bands
   # rather than hiding an anatomical seam with blur or paint.
   for ob in scene.objects:
    if ob.type!='LIGHT':continue
    if ob.name.startswith('Warm cinematic side key'):
     ob.location=(-1.25,-2.6,z+.70);ob.data.energy=150;ob.data.size=2.8
    elif ob.name.startswith('Soft neutral face fill'):
     ob.location=(1.25,-2.5,z+.18);ob.data.energy=130;ob.data.size=2.8
    elif ob.name.startswith('Subtle rim'):
     ob.location=(.60,1.7,z+.44);ob.data.energy=95;ob.data.size=1.9
    ob.rotation_euler=(Vector((0,0,z))-ob.location).to_track_quat('-Z','Y').to_euler()
   world.node_tree.nodes['Background'].inputs[1].default_value=.52
   scene.view_settings.look='AgX - Medium Low Contrast'
   for m in bpy.data.materials:
    if m.use_nodes and 'ARKIES' in m.name:
     for n in m.node_tree.nodes:
      if n.bl_idname=='ShaderNodeBsdfToon':n.inputs['Smooth'].default_value=.19
  a=math.radians(angle);dist=max(height*3,3.0)
  cam.location=(math.sin(a)*dist,-math.cos(a)*dist,z+(0.17 if name=='body_3quarter'else .018)*height/1.7)
  cam.rotation_euler=(Vector((0,0,z))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
  scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
  fn=dest/(role+'_'+name+'.png');scene.render.filepath=str(fn);bpy.ops.render.render(write_still=True)
  assert fn.exists()
  rendered.append({'view':name,'path':fn.name,'resolution':[w,h],'sha256':hashlib.sha256(fn.read_bytes()).hexdigest()})
 assert hashlib.sha256(p.read_bytes()).hexdigest()==raw_hash
 proof={'role':role,'source_file':p.name,'source_sha256':raw_hash,'raw_geometry_sha':rec['geometrySHA'],'rendered':rendered,'renderer':'Blender 4.3.2 CPU Cycles Toon/diffuse, AgX, exterior-only native Freestyle; no paid API','source_preserved':True,'artistic_approval':False}
 (dest/(role+'_native_cel_qa.json')).write_text(json.dumps(proof,indent=2));results.append(proof);print(role,'native cel actual rendered',len(rendered),flush=True)
(dest/'native_cel_batch_latest.json').write_text(json.dumps(results,indent=2))
