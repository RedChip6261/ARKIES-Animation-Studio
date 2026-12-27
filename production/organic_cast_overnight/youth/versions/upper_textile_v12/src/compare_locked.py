import sys,struct,hashlib
from pathlib import Path
from PIL import ImageDraw,ImageFont
from organic_cast import *
role=sys.argv[1]
path=Path(sys.argv[2])
o=OUT/role
b=path.read_bytes();sha=hashlib.sha256(b).hexdigest()
assert sha=='32467bc07d2171dbfdd488f030a499b6e9a505c724570debcb6bf535e721ff6c', 'Wrong locked Krishna source'
with path.open('rb') as f:
 f.seek(12);sz=struct.unpack('<II',f.read(8))[0];doc=json.loads(f.read(sz));f.read(8);data=f.read()
def get(k):
 a=doc['accessors'][k];q=doc['bufferViews'][a['bufferView']]
 dt={5125:'<u4',5123:'<u2',5126:'<f4',5121:'u1'}[a['componentType']]
 v0=np.frombuffer(data,dtype=dt,count={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]*a['count'],offset=q.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
 return v0/float(np.iinfo(dt).max) if a.get('normalized') else v0
K=Mesh()
for m in doc['meshes']:
 K.section(m['name'],None)
 for g in m['primitives']:
  a=g['attributes'];p=get(a['POSITION']);c=get(a['COLOR_0'])[:,:3];tri=get(g['indices']).reshape(-1,3)
  K.add(v(p[:,0],-p[:,2],p[:,1]),tri,np.where(c<.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055),1)
K.join();K.p=K.p.copy();K.p[:,2]-=K.p[:,2].min()
Q=Mesh();n=np.load(o/'native_eval.npz');Q.p=n['p'];Q.c=n['c'];Q.t=n['tri']
maxh=max(K.p[:,2].max(),Q.p[:,2].max());h=maxh*1.14
out=Image.new('RGB',(1440,860),'#18232B');d=ImageDraw.Draw(out)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',29)
sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
d.text((24,18),'ARKIES | exact locked Krishna vs '+role.title(),font=font,fill='white')
d.text((24,56),'Same camera, scale, light and floor • no resizing to mimic approved identity',font=sm,fill='#D6C9BA')
for i,(mesh,ang,lab) in enumerate([(K,0,'KRISHNA / LOCKED'),(Q,0,role.upper()+' / CANDIDATE'),(K,45,'KRISHNA / LOCKED'),(Q,45,role.upper()+' / CANDIDATE')]):
 # same fixed scene target height; both models retain independent measured size.
 target=np.array([0,(mesh.p[:,1].min()+mesh.p[:,1].max())/2,maxh*.5]);out.paste(view(mesh,ang,target=target,h=h,w=360,H=730,dist=4,p=mesh.p),(360*i,90));d.text((360*i+13,825),lab,font=sm,fill='white')
out.save(o/'locked_style_comparison.jpg',quality=93)
(o/'locked_style_reference.json').write_text(json.dumps({'source_sha256':sha,'krishna_height_m':float(K.p[:,2].max()),'candidate_height_m':float(Q.p[:,2].max()),'fixed_camera_h_m':float(h),'candidate_is_approved':False},indent=2))
print(sha,K.p[:,2].max(),Q.p[:,2].max())
