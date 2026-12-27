"""Extract only scalar radial/fold modulation from the user's locked approved
Krishna wardrobe, not body, face or donor garment geometry. Pattern adaptation
is authorized project continuity; exact approved GLB remains read-only."""
import json,struct,pathlib,numpy as np,hashlib
R=pathlib.Path(__file__).resolve().parents[1];f=R.parents[0]/'cast_latest/cast_repo/samples/Krishna_F001.glb';b=f.read_bytes();l=struct.unpack_from('<I',b,12)[0];m=json.loads(b[20:20+l]);bo=20+l+8
p=m['meshes'][3]['primitives'][0];a=m['accessors'][p['attributes']['POSITION']];v=m['bufferViews'][a['bufferView']];pos=np.frombuffer(b,'<f4',count=a['count']*3,offset=bo+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
# Exact wardrobe section topology: two independently generated 70x48 cloth
# grids, identified by connected-component inspection. No skin/faces retained.
starts=[1599,1599+3360+552+99*5+552];results={}
for i,off in enumerate(starts):
 q=pos[off:off+3360].reshape(70,48,3).astype(float);c=q.mean(1);d=q-c[:,None,:];t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];ax=np.sum(d*t[:,None,:],axis=2);rr=np.sqrt(np.maximum(1e-9,np.sum(d*d,axis=2)-ax*ax));r=rr/np.maximum(1e-6,rr.mean(1)[:,None]);dr=np.clip(r-1,-.32,.32);vertical=ax/np.maximum(1e-6,rr.mean(1)[:,None]);
 results[f'radial_{i}']=dr.astype('f');results[f'axial_{i}']=np.clip(vertical,-.25,.25).astype('f')
np.savez_compressed(R/'work/approved_cloth_scalar_patterns.npz',**results);json.dump({'source_blob_sha256':hashlib.sha256(b).hexdigest(),'source_role':'approved Krishna wardrobe only','data':'Scalar circumferential radial and axial folds, discarded all original positions/colours/indices','grid_shapes':[list(x.shape)for x in results.values()]},open(R/'work/approved_cloth_scalar_patterns.json','w'),indent=2)
