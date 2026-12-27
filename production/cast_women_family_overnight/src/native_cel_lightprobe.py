"""Low-resolution actual Eevee light-value probe to tune cel shading bands.
Uses selected native shader trial source, does not change final asset."""
import bpy,pathlib,sys
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_native_cel_studio.blend')));scene=bpy.context.scene
for mat in bpy.data.materials:
 if not mat.name.startswith('ARKIES'):continue
 n=mat.node_tree.nodes;links=mat.node_tree.links;rgb=next(x for x in n if x.bl_idname=='ShaderNodeShaderToRGB');em=next(x for x in n if x.bl_idname=='ShaderNodeEmission');links.new(rgb.outputs['Color'],em.inputs['Color']);em.inputs['Strength'].default_value=.5
scene.render.resolution_x=240;scene.render.resolution_y=300;scene.render.filepath=str(o/'native_cel_lightprobe.png')
try:scene.eevee.taa_render_samples=12
except Exception:pass
bpy.ops.render.render(write_still=True)
