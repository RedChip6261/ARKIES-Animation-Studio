import bpy,numpy as np,sys,pathlib,json,math,hashlib
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
args=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(args[0]);num=int(args[1]);s=bpy.context.scene
src=pathlib.Path(bpy.data.filepath);srcsha=hashlib.sha256(src.read_bytes()).hexdigest()
body=next(o for o in s.objects if o.type=='MESH' and 'connected cc0 body'in o.name.lower())
top=next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render)
belt=next(o for o in s.objects if o.name=='Woven continuous sash')
old=[o for o in s.objects if any(t in o.name for t in ['Shoulder attached flowing cloth panel','Teacher handloom cotton angavastram drape','Teacher modest inner cloth overlap','Authentic small teacher hair knot','Teacher knot coiled strand'])]
# Actual reference palette: brown upper, pale woven cream shawl. Preserve native topology and source for comparison.
def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def mat(name,hex):
 c=tuple(lin(int(hex[i:i+2],16)/255) for i in (0,2,4));m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.83;return m
brown=mat('Guru reference • warm umber cotton','6C5041');ivory=mat('Guru reference • undyed handloom cotton','C6B58C');edge=mat('Guru reference • woven selvedge','9A7D42')
# Original fitted garment stays intact; replace its materials only.
for i in range(len(top.data.materials)):top.data.materials[i]=brown
for o in old:o.hide_render=True;o.hide_viewport=True
N=100;W=23;F=[(i*W+j,i*W+j+1,(i+1)*W+j+1,(i+1)*W+j)for i in range(N-1)for j in range(W-1)];FS=[set(f)for f in F]
frames=[];rows=[]
for n in range(1,num+1):
 s.frame_set(n);bpy.context.view_layer.update();T=[tree(v,fs) for o in [body,top,belt] for v,fs,e in [geom(o)]]
 # Use moving physical torso coordinates from current bounds; do not impose frozen world coordinates.
 q=geom(top)[0]; bv=geom(belt)[0];z0=bv[:,2].max()+.003; zh=q[:,2].max()-.034; zmid=(z0+zh)/2
 center=(bv.min(0)+bv.max(0))/2; cx,cy=center[:2];width=.098
 P=[];hits=0
 for i,t in enumerate(np.linspace(0,1,N)):
  # Front diagonal rises to left shoulder, continuous rear falls vertically.
  if t<.42:
   u=t/.42; x=cx+.07*(1-u)-.13*u;z=z0+(zh-z0)*u; ang=0
  elif t<.58:
   u=(t-.42)/.16; x=cx-.13; z=zh-.026*math.sin(math.pi*u);ang=math.pi*u
  else:
   u=(t-.58)/.42;x=cx-.13+.035*u;z=zh-(zh-z0)*u;ang=math.pi
  normal=np.array([0,-math.cos(ang),math.sin(ang)])
  for j,w in enumerate(np.linspace(-.5,.5,W)):
   xj=x+w*width; p=np.array([xj,cy,z]); 
   # At the shoulder arc use side-dependent front-to-back origin and downward support.
   if .42<=t<.58:p[1]=cy-.071*math.cos(ang)
   org=Vector(p+normal*.27);d=Vector(-normal);h=[tt.ray_cast(org,d,.54)[0]for tt in T[:2]]
   h=[np.array(a) for a in h if a is not None]
   if h:
    p=max(h,key=lambda h:np.dot(h,normal));hits+=1
   else:
    p=p+normal*.08
   P.append(p+normal*(.004+.0050*(.5+.5*math.cos(4*math.pi*w+.30*math.sin(i*.10)))+.0012*math.sin(i*.16)))
 R=np.array(P).reshape(N,W,3)
 # smooth cross sections while retaining surface clearance.
 for _ in range(12):
  Q=R.copy();Q[1:-1]=.48*R[1:-1]+.26*(R[:-2]+R[2:]);Q[:,1:-1]=.84*Q[:,1:-1]+.08*(Q[:,:-2]+Q[:,2:]);R=Q
 V=R.reshape(-1,3);dirs=[]
 for t in np.linspace(0,1,N):
  ang=np.clip((t-.42)/.16,0,1)*math.pi;dirs.extend([[0,-math.cos(ang),math.sin(ang)]]*W)
 dirs=np.array(dirs);best=(1e9,None,None)
 # iterative local correction: all body, top, belt and self contacts
 for it in range(35):
  tr=tree(V,F);sets=[set(tr.overlap(t))for t in T]+[selfpairs(tr,FS)];c=list(map(len,sets))
  if sum(c)<best[0]:best=(sum(c),V.copy(),c)
  if not sum(c):break
  mask=np.zeros((N,W))
  for ps in sets[:3]:
   for a,b in ps:mask.ravel()[list(F[a])]=1
  for a,b in sets[-1]:mask.ravel()[list(F[a])+list(F[b])]=1
  for _ in range(2):
   mm=mask.copy();mm[1:-1]=np.maximum(mm[1:-1],.6*(mask[:-2]+mask[2:]));mm[:,1:-1]=np.maximum(mm[:,1:-1],.6*(mask[:,:-2]+mask[:,2:]));mask=np.clip(mm,0,1)
  V+=dirs*mask.reshape(-1,1)*.0016
 _,V,c=best;frames.append(V);rows.append({'frame':n,'contacts':c,'ray_support_fraction':hits/(N*W)})
 print(rows[-1],flush=True)
s.frame_set(1);m=bpy.data.meshes.new('Guru single continuous cotton shawl');m.from_pydata(frames[0].tolist(),[],F);m.update();o=bpy.data.objects.new('Guru • connected front shoulder back cotton angavastram',m);s.collection.objects.link(o);o.data.materials.append(ivory);o.data.materials.append(edge)
for j,p in enumerate(m.polygons):p.use_smooth=True;p.material_index=1 if j%(W-1) in (0,W-2) else 0
o.shape_key_add(name='Basis')
for n,V in enumerate(frames[1:],2):
 k=o.shape_key_add(name=f'Native cloth pose {n:03}');k.data.foreach_set('co',V.astype('f').ravel())
 for t,v in ((n-1,0.),(n,1.),(n+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
if len(frames)>1:
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==srcsha
dest.with_suffix('.json').write_text(json.dumps({'source_sha':srcsha,'candidate_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows},indent=2))
