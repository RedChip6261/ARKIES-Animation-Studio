import sys,struct,os
sys.path.insert(0,'src')
from form import *
from PIL import ImageDraw,ImageFont
name,path,outp=sys.argv[1:4]
M=Mesh()
with open(path,'rb')as stream:
 stream.seek(12);sz=struct.unpack('<II',stream.read(8))[0];doc=json.loads(stream.read(sz));stream.read(8);data=stream.read()
def read(k):
 f=doc['accessors'][k];q=doc['bufferViews'][f['bufferView']]
 dtype={5125:'<u4',5123:'<u2',5126:'<f4',5121:'u1'}[f['componentType']]
 values=np.frombuffer(data,dtype=dtype,count={'VEC3':3,'VEC4':4,'SCALAR':1}[f['type']]*f['count'],offset=q.get('byteOffset',0)+f.get('byteOffset',0)).reshape(f['count'],-1)
 if f.get('normalized'):values=values/float(np.iinfo(dtype).max)
 return values
for m in doc['meshes']:
 M.section(name+' / '+m['name'],None)
 for g in m['primitives']:
  a=g['attributes'];p=read(a['POSITION']);c=read(a['COLOR_0'])[:,:3];tri=read(g['indices']).reshape(-1,3)
  P=v(p[:,0],-p[:,2],p[:,1])
  M.add(P,tri,np.where(c<.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055),1)
M.join()
print(name, M.p.min(0),M.p.max(0),len(M.p),len(M.t))
zmin,zmax=M.p[:,2].min(),M.p[:,2].max();ctr=(M.p.min(0)+M.p.max(0))/2;out=Image.new('RGB',(1920,815),'#202A31');d=ImageDraw.Draw(out)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
d.text((28,20),'ARKIES | '+name.upper()+' — original locked source reconstruction',font=font,fill='white')
d.text((28,57),'Frame 38 from original Three.js capture path • unchanged design • four genuine C++ camera views',font=small,fill='#C6D4D6')
for k,(a,label) in enumerate(zip([0,45,90,180],['FRONT','THREE-QUARTER','PROFILE','BACK'])):
 im=view(M,a,target=ctr,h=(zmax-zmin)*1.13,w=480,H=700,dist=4,p=M.p);out.paste(im,(k*480,90));d.text((k*480+16,790),label,font=small,fill='white')
out.save(outp,quality=94)
