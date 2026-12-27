import bpy,numpy as np,json
from pathlib import Path
import os
P=Path(os.environ["ARKIES_AMMAMMA_STUDIO"]).resolve();meta=json.load(open(P/'work/parts.json'));a=np.load('hand_refinement_native.npz');o=bpy.data.objects[meta['sections'][0][0]];old=o.data
assert len(old.vertices)==9615 and old.shape_keys is None
verts=a['vertices'];tri=a['tri'];w=a['weights'];names=list(meta['rig'])[:w.shape[1]];colors=a['colors']
mesh=bpy.data.meshes.new('Body and hands • articulated local refinement');mesh.from_pydata(verts.tolist(),[],tri.tolist());mesh.update()
for m in old.materials:mesh.materials.append(m)
mesh.polygons.foreach_set('material_index',np.ones(len(tri),'i'));mesh.polygons.foreach_set('use_smooth',np.ones(len(tri),bool))
col=np.where(colors<=.04045,colors/12.92,((colors+.055)/1.055)**2.4)
attr=mesh.color_attributes.new('Pigment','FLOAT_COLOR','POINT');attr.data.foreach_set('color',np.column_stack([col,np.ones(len(col),'f')]).astype('f').ravel())
o.data=mesh
for j,name in enumerate(names):
 g=o.vertex_groups.get(name)
 if g is None:g=o.vertex_groups.new(name=name)
 for i in np.flatnonzero(w[:,j]>1.e-7):g.add([int(i)],float(w[i,j]),'REPLACE')
bpy.context.scene.frame_set(136);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('Ammamma_Quad_Drape_V4_HandRefined.blend').resolve()),compress=True)
print('New actual native body',len(mesh.vertices),len(mesh.polygons),'rig groups',len(o.vertex_groups))
