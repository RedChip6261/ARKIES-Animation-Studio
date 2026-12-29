"""Apply actual C++ modal nodes to real evaluated sari grid; compare native
body, tunic and self intersection counts for every animation frame."""
import bpy,numpy as np,sys,pathlib,struct,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs
args=sys.argv[sys.argv.index('--')+1:];inp=pathlib.Path(args[0]);out=pathlib.Path(args[1])
with inp.open('rb')as f:
 n,R,C=struct.unpack('<3i',f.read(12));drive=np.fromfile(f,dtype='<f4').reshape(n,R,C,3)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
body=next(o for o in objs if 'integrated cc0 body' in o.name.lower())
choli=next(o for o in objs if 'fitted choli/tunic' in o.name.lower())
sari=next(o for o in objs if 'connected native woven' in o.name.lower())
scene=bpy.context.scene;assert n==scene.frame_end-scene.frame_start+1
def modal_grid(V,grid):
 assert len(V)==33449
 q=V.copy();rings=V[:14688].reshape(102,144,3);dr=np.zeros_like(rings)
 # Mapping exact source garment grid, from anchored top to free bottom.
 for i in range(102):
  h=1-i/101;y=h*(R-1);a=int(y);b=min(a+1,R-1);f=y-a
  center=rings[i].mean(0)
  for j in range(144):
   u=j/144*C;x=int(u)%C;xx=(x+1)%C;s=u-int(u)
   v=(grid[a,x]*(1-s)+grid[a,xx]*s)*(1-f)+(grid[b,x]*(1-s)+grid[b,xx]*s)*f
   radial=rings[i,j]-center;radial[2]=0;radial/=max(np.linalg.norm(radial),1e-10)
   dr[i,j]=radial*v[0]+np.array([v[2],0,v[1]])
 q[:14688]+=dr.reshape(-1,3);return q
records=[]
for i in range(n):
 scene.frame_set(scene.frame_start+i);bpy.context.view_layer.update()
 B,BF,BE=geom(body);U,UF,UE=geom(choli);S,SF,SE=geom(sari);bt=tree(B,BF);ut=tree(U,UF);F=[set(f)for f in SF]
 def audit(S):
  t=tree(S,SF);return {'body':len(t.overlap(bt)),'choli':len(t.overlap(ut)),'self':len(selfpairs(t,F))}
 baseline=audit(S);Q=modal_grid(S,drive[i]);changed=audit(Q)
 records.append({'frame':scene.frame_start+i,'baseline':baseline,'modal':changed,'modal_peak_mm':float(np.linalg.norm(Q-S,axis=1).max()*1000)})
 print(i+1,baseline,changed,flush=True)
r={'frames':records,'actual_native_source_sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'modal_sha256':hashlib.sha256(inp.read_bytes()).hexdigest(),'scope':'raw actual evaluated garment modal pass before contact solving; not approved'}
out.write_text(json.dumps(r,indent=2))
