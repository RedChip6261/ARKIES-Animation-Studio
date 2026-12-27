"""Apply isolated posterior drape candidate to byte-identical approved Astra source.
Run: blender -b Ammamma.blend --python-exit-code 1 -P apply_patch.py -- Ammamma_drape_patch.npz Corrected.blend
"""
import bpy,numpy as np,hashlib,sys
from pathlib import Path
expected='73aec46e89420c90d7060e8f76bd67d47686d803126b0dd39520c590614239c3'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==expected, 'Exact source does not match; stop'
patch,out=sys.argv[sys.argv.index('--')+1:]
assert Path(out).resolve()!=Path(bpy.data.filepath).resolve() and not Path(out).exists()
names=['031 • Pallu','033 • Mango weave','032 • Wrapped pleats','034 • Hem weave']
with np.load(patch) as z:
 for i,n in enumerate(names):
  o=bpy.data.objects[n];p=z[f'mesh{i}'];assert p.shape==(len(o.data.vertices),3) and np.isfinite(p).all()
  o.data.vertices.foreach_set('co',p.ravel());o.data.update()
bpy.context.scene.frame_set(136)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()),compress=True)
