"""Actual Eevee native cel-material studio benchmark, isolated from selected
 assets. Offline shader graph; no image generator or paid service."""
import bpy,json,pathlib,sys,math,numpy as np
from mathutils import Vector
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_native.blend')));scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
# Actual diffuse shading converted to stepped warm/cool bands, multiplied by
# the existing exact per-vertex character color field. Native materials remain editable.
for mat in bpy.data.materials:
 if not mat.name.startswith('ARKIES'):continue
 mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();links=mat.node_tree.links
 v=n.new('ShaderNodeVertexColor');v.layer_name='ARKIES_sRGB';diff=n.new('ShaderNodeBsdfDiffuse');diff.inputs['Color'].default_value=(.8,.8,.8,1);diff.inputs['Roughness'].default_value=.42
 rgb=n.new('ShaderNodeShaderToRGB');links.new(diff.outputs['BSDF'],rgb.inputs['Shader']);gray=n.new('ShaderNodeRGBToBW');links.new(rgb.outputs['Color'],gray.inputs['Color']);ramp=n.new('ShaderNodeValToRGB');cr=ramp.color_ramp;cr.interpolation='EASE';cr.elements.remove(cr.elements[1]);cr.elements[0].position=0;cr.elements[0].color=(.30,.37,.49,1)
 for pos,c in [(0.19,(.44,.49,.65,1)),(.25,(.59,.60,.71,1)),(.48,(.90,.83,.72,1)),(.54,(1.0,.95,.87,1)),(.88,(1.0,1.0,.97,1))]:e=cr.elements.new(pos);e.color=c
 links.new(gray.outputs['Val'],ramp.inputs['Fac']);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;links.new(v.outputs['Color'],mix.inputs[1]);links.new(ramp.outputs['Color'],mix.inputs[2]);em=n.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1.0;links.new(mix.outputs['Color'],em.inputs['Color']);out=n.new('ShaderNodeOutputMaterial');links.new(em.outputs['Emission'],out.inputs['Surface'])
 # Explicit node layout for user inspection in Blender.
 for i,x in enumerate([v,diff,rgb,gray,ramp,mix,em,out]):x.location=(i*190,0 if i else 300)
rec=json.load(open(o/'native.json'));P=np.load(o/'geometry.npz')['p'];lo=P.min(0);hi=P.max(0);h=max(hi-lo);center=Vector(tuple((lo+hi)/2));world=bpy.data.worlds.new('ARKIES cel studio');scene.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.18,.24,.31,1);bg.inputs['Strength'].default_value=.24
# Neutral native studio floor and physical contact grounding.
bpy.ops.mesh.primitive_plane_add(size=h*18,location=(0,0,float(lo[2])-.0002));floor=bpy.context.object;floor.name='Studio floor • character check';mat=bpy.data.materials.new('Studio neutral matte');mat.diffuse_color=(.12,.16,.20,1);floor.data.materials.append(mat)
def lamp(name,kind,loc,energy,color,size=None):
 ld=bpy.data.lights.new(name,kind);ld.energy=energy;ld.color=color;o=bpy.data.objects.new(name,ld);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler();
 if size:ld.shape='DISK';ld.size=size
 return o
lamp('Warm soft key','AREA',center+Vector((-2,-3,4))*h,650*h*h,(1,.85,.68),2.1*h);lamp('Cool fill','AREA',center+Vector((3,-1,2))*h,210*h*h,(.62,.78,1),2.5*h);lamp('Subtle warm rim','AREA',center+Vector((1,3,3))*h,320*h*h,(1,.72,.43),1.9*h)
cam=scene.camera;cam.data.type='ORTHO';cam.data.ortho_scale=h*1.42;angle=math.radians(35);cam.location=center+Vector((math.sin(angle),-math.cos(angle),.055))*h*5;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=480;scene.render.resolution_y=600;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.filepath=str(o/'native_cel_studio.png')
try:scene.eevee.taa_render_samples=32
except Exception:pass
scene['review_scope']='Actual native Eevee cel-material studio benchmark; not artistic or dynamic approval.'
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_native_cel_studio.blend')),compress=True);bpy.ops.render.render(write_still=True);print('NATIVE CEL actual Eevee render',scene.render.filepath,flush=True)
