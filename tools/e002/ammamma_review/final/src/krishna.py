"""Read the supplied, approved Krishna GLB without changing his geometry."""
from form import *
import struct
def add(M,off=(0,0,0),angle=0.):
 with open('ref/Krishna_ThreeJS/samples/Krishna_F001.glb','rb')as stream:
  stream.seek(12);sz=struct.unpack('<II',stream.read(8))[0];doc=json.loads(stream.read(sz));stream.read(8);data=stream.read()
 def read(k):
  f=doc['accessors'][k];q=doc['bufferViews'][f['bufferView']]
  dtype={5125:'<u4',5123:'<u2',5126:'<f4',5121:'u1'}[f['componentType']]
  values=np.frombuffer(data,dtype=dtype,count={'VEC3':3,'VEC4':4,'SCALAR':1}[f['type']]*f['count'],offset=q.get('byteOffset',0)+f.get('byteOffset',0)).reshape(f['count'],-1)
  if f.get('normalized'):values=values/float(np.iinfo(dtype).max)
  return values
 for m in doc['meshes']:
  M.section('Krishna / '+m['name'],None)
  for g in m['primitives']:
   a=g['attributes'];p=read(a['POSITION']);c=read(a['COLOR_0'])[:,:3];tri=read(g['indices']).reshape(-1,3)
   P=v(p[:,0],-p[:,2],p[:,1])@rotate([0,0,1],np.deg2rad(angle)).T+off
   M.add(P,tri,np.where(c<.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055),1)
