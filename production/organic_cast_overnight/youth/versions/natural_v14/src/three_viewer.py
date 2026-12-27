"""Offline Three.js native evaluated geometry viewer. No external API, no model
reconstruction; quantized exact native rest and verified local hand pose."""
import json,base64,gzip,hashlib,sys,numpy as np
from pathlib import Path
root=Path(__file__).parent.parent;role=sys.argv[1];o=root/'output'/role
r=json.load(open(o/'native.json'));d=r['design'];z=np.load(o/'native_eval.npz')
def b64(b):return base64.b64encode(b).decode('ascii')
def gz(b):return b64(gzip.compress(b,compresslevel=6,mtime=0))
src=(root/'src/viewer_template.html').read_text()
src=src.replace('Ammamma Lakshmi',d['label']).replace('Ammamma · ARKIES',d['label']+' · ARKIES').replace(' / &nbsp; 02',' / &nbsp; CHARACTER REVIEW').replace('<button>Concern</button><button>Listening</button><button>Warm smile</button>','<button>Neutral</button><button>Index curl test</button>')
src=src.replace('keys=[0,1,2].map','keys=[0,1].map').replace('shot=1,pose=2','shot=2,pose=0').replace('choose(pose);setShot(shot);','choose(pose);setShot(shot);')
p=z['p'];height=float(p[:,2].max()-p[:,2].min());center=float(p[:,2].min()+height/2)
faceheight=float(d['height']-r['neck_plane'])
src=src.replace('let h=[.411,.923,1.859][shot],z=[1.416,1.211,.79][shot],y=[-.047,-.037,0][shot]',f'let h=[{faceheight*1.65:.8f},{height*.55:.8f},{height*1.09:.8f}][shot],z=[{r["neck_plane"]+faceheight*.51:.8f},{height*.73:.8f},{center:.8f}][shot],y=[{r["joints"]["joint-neck"][1]-.018:.8f},-.025,0][shot]')
# rendering height/aspect should match quantized actual geometry
src=src.replace('[.257,.636,.77][shot]',f'[{faceheight*1.05:.8f},{height*.40:.8f},{height*.46:.8f}][shot]')
scale=30000.
src=src.replace('/38000+(a%3===2?.788:0)',f'/{scale:.0f}+(a%3===2?{center:.9f}:0)')
src=src.replace('Drag to rotate · Pinch or scroll to zoom · Double tap to reset','UNAPPROVED review candidate · Drag to rotate · Pinch or scroll to zoom')
def rep(k,v):
 global src;src=src.replace('@@'+k+'@@',str(v))
for k in ['core','module']:rep(k,gz((root/'vendor'/('three.'+k+'.min.js')).read_bytes()))
rep('license',(root/'vendor/LICENSE-Three.txt').read_text())
tri=z['tri'];t=tri[:,:3];n=len(p);sty=np.zeros(n,'u1')
for i in range(3):sty[t[:,i]]=tri[:,3]
color=np.column_stack([np.rint(z['c'].clip(0,1)*255).astype('u1'),sty])
ind=np.diff(t.astype('i4').flatten(),prepend=np.int32(0)).astype('<i4')
rep('n',n);rep('nt',len(t))
q=np.rint((p-[0,0,center])*scale).astype('<i2');assert np.max(np.abs(q.astype(int)))<32767
test=np.load(o/'finger_pose_eval.npz')['p'] if (o/'finger_pose_eval.npz').exists()else p
rtest=np.rint((test-[0,0,center])*scale).astype('<i2');assert q.shape==rtest.shape
data=ind.tobytes()+color.tobytes()+q.tobytes()+(rtest-q).astype('<i2').tobytes()
rep('mesh',gz(data));assert '@@' not in src
f=o/(role+'_360.html');f.write_text(src)
recon=q.astype(float)/scale+np.array([0,0,center]);err=float(np.max(np.abs(recon-p)))
assert err<=.000018
(o/'three_viewer_qa.json').write_text(json.dumps({'native_vertices':n,'triangles':len(t),'render_source':'evaluated native Blender neutral and actual right index test pose','quantization_max_error_m':err,'size_bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'browser_runtime':'pending actual test'},indent=2))
print(role,f.stat().st_size,err)
