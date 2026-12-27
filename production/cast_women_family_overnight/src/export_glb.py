"""Export exact native review geometry as glTF binary without model simplification."""
import numpy as np, json, pathlib, struct, sys, hashlib
root=pathlib.Path(__file__).resolve().parents[1];role=sys.argv[1];out=root/'output'/role
g=np.load(out/'geometry.npz');p=g['p'].astype('<f4');c=np.clip(g['c'],0,1);c=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4).astype('<f4')
# Blender Z-up to GLTF Y-up, no mirroring; exact geometry only coordinate conversion.
pos=np.column_stack([p[:,0],p[:,2],-p[:,1]]).astype('<f4')
t=g['tri'][:,:3].astype('<u4').reshape(-1);assert t.min()>=0 and t.max()<len(pos)
a=[pos.tobytes(),c.tobytes(),t.tobytes()]
chunks=[];offset=0
for b in a:chunks.append((offset,len(b)));offset+=len(b)
model=dict(asset=dict(version='2.0',generator='ARKIES exact native review export'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=role)],meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,COLOR_0=1),indices=2,material=0)])],materials=[dict(name='ARKIES vertex colors',pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=.84),doubleSided=True)],buffers=[dict(byteLength=offset)],bufferViews=[dict(buffer=0,byteOffset=o,byteLength=l,target=34963 if i==2 else 34962)for i,(o,l) in enumerate(chunks)],accessors=[dict(bufferView=0,componentType=5126,count=len(pos),type='VEC3',min=pos.min(0).tolist(),max=pos.max(0).tolist()),dict(bufferView=1,componentType=5126,count=len(c),type='VEC3'),dict(bufferView=2,componentType=5125,count=len(t),type='SCALAR')])
js=json.dumps(model,separators=(',',':')).encode();js+=b' ' *((4-len(js)%4)%4);binary=b''.join(a);binary+=b'\x00' *((4-len(binary)%4)%4)
file=out/(role+'.glb');file.write_bytes(struct.pack('<III',0x46546c67,2,12+8+len(js)+8+len(binary))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(binary),0x004e4942)+binary)
print(role,len(pos),len(t)//3,hashlib.sha256(file.read_bytes()).hexdigest())
