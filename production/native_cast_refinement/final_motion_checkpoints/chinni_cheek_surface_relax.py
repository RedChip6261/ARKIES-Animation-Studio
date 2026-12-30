import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import lapfun
s=bpy.context.scene;dest=pathlib.Path(sys.argv[-1]);o=next(o for o in s.objects if 'continuous organic'in o.name);keys=o.data.shape_keys.key_blocks;B=np.array([v.co[:]for v in keys['Basis'].data]);lap=lapfun(np.array([tuple(e.vertices)for e in o.data.edges]),len(B));x,y,z=B.T
# actual cheek surface between outer orbit and muzzle, suppress angular remesh folds without flattening nose, lips, ears or crown
mask=np.exp(-((np.abs(x)-.042)/.018)**2)*np.exp(-((z-.275)/.026)**2)*np.clip((-y-.016)/.04,0,1)
mask*=1-.8*np.exp(-((z-.299)/.009)**2)
W=B.copy()
for i in range(12):
 W+=.36*(lap(W)-W)*mask[:,None]
 W-=.32*(lap(W)-W)*mask[:,None]
D=W-B;maxd=np.linalg.norm(D,axis=1);D*=np.minimum(1.,.0028/np.maximum(maxd,1e-12))[:,None]
for k in keys:
 Q=np.array([v.co[:]for v in k.data])+D;k.data.foreach_set('co',Q.astype('f').ravel())
o.data.update();s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'max_move_mm':float(np.linalg.norm(D,axis=1).max()*1000),'changed_vertices':int((np.linalg.norm(D,axis=1)>1e-6).sum())},indent=2))
