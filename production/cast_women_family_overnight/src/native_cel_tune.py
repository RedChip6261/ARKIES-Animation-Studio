"""Tune actual Eevee cel bands from the measured lightprobe rather than
flattening all lit surfaces; isolated studio shader candidate."""
import bpy,pathlib,sys
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_native_cel_studio.blend')));scene=bpy.context.scene
for mat in bpy.data.materials:
 if not mat.name.startswith('ARKIES'):continue
 n=mat.node_tree.nodes;links=mat.node_tree.links;gray=next(x for x in n if x.bl_idname=='ShaderNodeRGBToBW');ramp=next(x for x in n if x.bl_idname=='ShaderNodeValToRGB');
 scale=n.new('ShaderNodeMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=.56;scale.location=(gray.location.x+160,gray.location.y-160);links.new(gray.outputs['Val'],scale.inputs[0]);links.new(scale.outputs[0],ramp.inputs['Fac']);cr=ramp.color_ramp
 while len(cr.elements)>1:cr.elements.remove(cr.elements[-1])
 cr.interpolation='EASE';cr.elements[0].position=0;cr.elements[0].color=(.27,.33,.47,1)
 for pos,c in [(.16,(.33,.38,.51,1)),(.28,(.44,.46,.59,1)),(.34,(.62,.61,.68,1)),(.56,(.72,.67,.65,1)),(.64,(.91,.84,.75,1)),(.90,(1.,.96,.90,1))]:e=cr.elements.new(pos);e.color=c
scene.render.resolution_x=360;scene.render.resolution_y=480;scene.render.filepath=str(o/'native_cel_studio_v2.png')
try:scene.eevee.taa_render_samples=16
except Exception:pass
scene['review_scope']='Measured toon band candidate v2, native Eevee; visual motion approval pending.'
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_native_cel_studio_v2.blend')),compress=True);bpy.ops.render.render(write_still=True)
