import bpy as b,sys,os
for f in sys.argv[sys.argv.index('--')+1:]:
 b.ops.wm.open_mainfile(filepath=os.path.abspath(f))
 for m in b.data.materials:
  if not m.node_tree:continue
  t=m.node_tree
  v=next((n for n in t.nodes if n.type=='VERTEX_COLOR'),None)
  if not v:continue
  shader=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
  t.links.new(v.outputs[0],shader.inputs['Base Color'])
  t.links.new(shader.outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
 b.ops.export_scene.gltf(filepath=os.path.abspath(f[:-6]+'.glb'),export_animations=False,export_skins=True,export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_cameras=False,export_lights=False)
