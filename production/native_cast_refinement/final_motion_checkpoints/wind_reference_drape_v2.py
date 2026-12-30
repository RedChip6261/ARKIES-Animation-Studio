"""Reference-driven, actual native shoulder-to-hem cloak, open side arm slots, 49 editable pose keys."""
import bpy,numpy as np,sys,pathlib,json,math,hashlib
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
args=sys.argv[sys.argv.index('--')+1:];role,dest,framespec=args;dest=pathlib.Path(dest);fr=[int(i)for i in framespec.split(',')];s=bpy.context.scene
src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest()
body=next(o for o in s.objects if o.type=='MESH' and 'connected cc0 body'in o.name.lower())
top=next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render)
belt=next(o for o in s.objects if 'native coherent woven continuous sash'in o.name.lower() and not o.hide_render)
lower=next(o for o in s.objects if 'native coherent single lower robe'in o.name.lower() and not o.hide_render)
obs=[body,top,belt,lower]
def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def mat(n,h):
 c=tuple(lin(int(h[i:i+2],16)/255)for i in (0,2,4));m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.83;return m
colors={'king':('C49C52','E2CFA2'),'kalanemi':('2A272D','55505A'),'wind_master':('688A97','C3CFC0')}
fabric,edge=map(lambda x:mat(role+' woven '+x,x),colors[role])
# Existing angular lapels kept hidden as source evidence, not destroyed. Original base robe and crown unchanged.
old=[o for o in s.objects if not o.hide_render and any(k in o.name.lower() for k in (('royal broad embroidered court lapel','royal under collar lapel') if role=='king' else ('ash-black angular high dried-red robe collar',) if role=='kalanemi' else ('wind master flowing pale scarf fold','wind master returning scarf layer')))]
for o in old:o.hide_render=True;o.hide_viewport=True
N,W=140,33;fs=[];meta=[]
# Each side is a true continuous front-shoulder-back panel; the back center seam bridges both panels.
for side in range(1 if role=="wind_master" else 2):
 off=side*N*W
 for i in range(N-1):
  for j in range(W-1):
   f=(off+i*W+j,off+i*W+j+1,off+(i+1)*W+j+1,off+(i+1)*W+j)
   fs.append(f if side==1 else f[::-1]);meta.append((i,j,'strip'))
# Back seam physically joins the panels below neck.
for i in range(86,N-1) if role!="wind_master" else []:
 fs.append((N*W+i*W,N*W+(i+1)*W,(i+1)*W,i*W));meta.append((i,0,'back'))
FS=[set(x)for x in fs]
allframes=[];rows=[]
for f in fr:
 s.frame_set(f);bpy.context.view_layer.update();Q=geom(top)[0];B=geom(belt)[0];L=geom(lower)[0]
 # Find central torso origin from belt and upper shoulder midpoint, not arm extent.
 bcx=(B[:,0].min()+B[:,0].max())/2;bcy=(B[:,1].min()+B[:,1].max())/2;zh=Q[:,2].max()-.025;hem=L[:,2].min()+.025
 T=[tree(v,g) for o in obs for v,g,e in [geom(o)]]
 R=np.zeros((1 if role=="wind_master" else 2,N,W,3));D=np.zeros_like(R);support=np.zeros((len(R),N,W));hits=0
 for sid,sign in enumerate((-1,) if role=="wind_master" else (-1,1)):
  for i,t in enumerate(np.linspace(0,1,N)):
   if t<.445:
    v=t/.445;z=hem+(zh-hem)*v;ang=0
    # closed upper sternum opening, hem parted; outer flows toward shoulder
    inner=.135*(1-v)**1.7+.014+.081*v**12
    outer=.228+.020*math.sin(math.pi*v)-.052*math.sin(math.pi*v)**2+.012*v
   elif t<.56:
    v=(t-.445)/.115;ang=math.pi*v;z=zh-.032*math.sin(ang);inner=.095-.008*v;outer=.240-.015*math.sin(ang)
   else:
    v=(t-.56)/.44;ang=math.pi;z=zh-(zh-hem)*v
    inner=.087*max(0,1-v*7);outer=.225+.025*v
   if role=='wind_master':
    # Single reference teal elongated side drape. Keep the pale coat visible.
    if t<.445:
     v=t/.445;inner=.136*(1-v)**2+.025+.05*v**12;outer=.185+.014*v
    elif t<.56:inner=.075;outer=.198
    else:
     v=(t-.56)/.44;inner=.055+.085*v**2;outer=.198-.009*v

   normal=np.array([0,-math.cos(ang),math.sin(ang)]);D[sid,i,:,:]=normal
   for j,u in enumerate(np.linspace(0,1,W)):
    x=bcx+sign*(inner+(outer-inner)*u);p=np.array([x,bcy,z])
    if .445<=t<.56:
     # A true shoulder wrap: neck radius is excluded; never raycast upward into the skull.
     p[1]=bcy-.126*math.cos(ang)
     p[2]=zh-.028*u+.054*math.sin(ang)
     h=T[1].ray_cast(Vector((p[0],p[1],zh+.14)),Vector((0,0,-1)),.20)[0]
     if h is not None:p[2]=max(p[2],h.z+.010);hits+=1
     R[sid,i,j]=p
     support[sid,i,j]=0
     continue
    org=Vector(p+normal*.40);d=Vector(-normal);hh=[tt.ray_cast(org,d,.75)[0]for tt in T]
    hh=[np.array(h)for h in hh if h is not None]
    if hh:
     q=max(hh,key=lambda h:np.dot(h-p,normal));dist=float(np.dot(q-p,normal));hits+=1
    else:dist=.130 if z>B[:,2].max() else .155
    support[sid,i,j]=max(dist,0)
    R[sid,i,j]=p
 # Broad gravity-hanging rows use the outer actual garment envelope rather than following every skin recess.
 for sid in range(len(R)):
  for i,t in enumerate(np.linspace(0,1,N)):
   if .445<=t<.56:continue
   normal=D[sid,i,0]
   depth=max(.115,float(np.max(support[sid,i]))+.012)
   # Avoid local folds on the unsupported row and join the neck/shoulder curve naturally.
   for j,u in enumerate(np.linspace(0,1,W)):
    bump=.005*(.5+.5*math.cos(5*math.pi*u+.4*math.sin(t*7)))
    local=max(support[sid,i,j]+.009,depth-.006)
    R[sid,i,j]+=normal*(local+bump)
 # Smooth x/y/z distortion; shoulder transition is rounded. Preserve enough cloth coverage.
 for _ in range(18):
  q=R.copy();q[:,1:-1]=.60*R[:,1:-1]+.20*(R[:,:-2]+R[:,2:]);q[:,:,1:-1]=.78*q[:,:,1:-1]+.11*(q[:,:,:-2]+q[:,:,2:]);R=q
 # Back seam sits on nearly coincident edges, use a narrow 2mm gap for nondegenerate bridge.
 for i in range(86,N) if role!="wind_master" else []:
  mid=(R[0,i,0]+R[1,i,0])*.5;mid[1]=max(R[0,i,0,1],R[1,i,0,1])+.012;R[0,i,0]=mid+[-.001,0,0];R[1,i,0]=mid+[.001,0,0]
 V=R.reshape(-1,3);dirs=D.reshape(-1,3);best=(1e12,None,None)
 for it in range(54):
  tt=tree(V,fs);ps=[set(tt.overlap(t))for t in T]+[selfpairs(tt,FS)];counts=list(map(len,ps))
  if sum(counts)<best[0]:best=(sum(counts),V.copy(),counts)
  if not sum(counts):break
  mask=np.zeros((len(R),N,W))
  for pp in ps[:4]:
   for a,b in pp:mask.ravel()[list(fs[a])]=1
  for a,b in ps[-1]:mask.ravel()[list(fs[a])+list(fs[b])]=1
  for j in range(3):
   q=mask.copy();q[:,1:-1]=np.maximum(q[:,1:-1],.50*(mask[:,:-2]+mask[:,2:]));q[:,:,1:-1]=np.maximum(q[:,:,1:-1],.50*(mask[:,:,:-2]+mask[:,:,2:]));mask=np.clip(q,0,1)
  V+=dirs*mask.reshape(-1,1)*.0022
 _,V,c=best;allframes.append(V)
 rows.append({'frame':f,'contacts':c,'support_ray_fraction':hits/(len(R)*N*W)});print(role,rows[-1],flush=True)
s.frame_set(fr[0]);m=bpy.data.meshes.new(role+' continuous woven mantle');m.from_pydata(allframes[0].tolist(),[],fs);m.update();o=bpy.data.objects.new(role+' • native connected shoulder and long mantle',m);s.collection.objects.link(o);m.materials.append(fabric);m.materials.append(edge)
for p,(i,j,kind) in zip(m.polygons,meta):
 p.use_smooth=True;p.material_index=1 if kind=='strip' and (j in (0,W-2) or i in (0,N-2)) else 0
# Correct outward winding for both front/back from actual geometric normals if required by sampling.
for side in range(1 if role=="wind_master" else 2):
 p=m.polygons[side*(N-1)*(W-1)+10*(W-1)+10];print('front normal',side,p.normal[:],flush=True)
o.shape_key_add(name='Basis')
for f,V in zip(fr[1:],allframes[1:]):
 k=o.shape_key_add(name=f'Native mantle pose {f:03}');k.data.foreach_set('co',V.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
if len(fr)>1:
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(fr[0]);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'role':role,'source_sha':sha,'candidate_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'hidden_source':[o.name for o in old],'vertices':len(allframes[0]),'rows':rows},indent=2))
