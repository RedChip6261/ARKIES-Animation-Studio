import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;src=pathlib.Path(bpy.data.filepath);dest=pathlib.Path(sys.argv[-1])
body=next(o for o in s.objects if 'connected cc0 body'in o.name.lower());top=next(o for o in s.objects if 'continuous fitted torso'in o.name.lower()and not o.hide_render);belt=next(o for o in s.objects if not o.hide_render and o.name=='Woven continuous sash');lower=next(o for o in s.objects if not o.hide_render and 'native coherent continuous bifurcating tailored dhoti'in o.name.lower())
old=next(o for o in s.objects if not o.hide_render and 'scribe modest cream collar'in o.name.lower());old.hide_render=True;old.hide_viewport=True
def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def mat(n,h):
 c=tuple(lin(int(h[i:i+2],16)/255)for i in (0,2,4));m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.83;return m
brown=mat('Scribe reference warm earth cotton','705D4A');cream=mat('Scribe reference undyed cotton','D5C8AD');sage=mat('Scribe reference muted sage woven belt','82907F');seam=mat('Scribe reference deep edge woven panel','594B3D')
for o,m in [(top,brown),(lower,cream),(belt,sage)]:
 for i in range(len(o.data.materials)):o.data.materials[i]=m
# Existing sewn shirt edges match base material and remain actual geometry.
for o in s.objects:
 if not o.hide_render and o.type=='MESH' and 'rebuilt sewn edge from actual corrected boundary'in o.name.lower():
  for i in range(len(o.data.materials)):o.data.materials[i]=brown
N,W=64,13;F=[(i*W+j,i*W+j+1,(i+1)*W+j+1,(i+1)*W+j)for i in range(N-1)for j in range(W-1)];FS=[set(x)for x in F];frames=[];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();U=geom(top)[0];B=geom(belt)[0];ctr=(B.min(0)+B.max(0))/2;z0=B[:,2].max()+.004;zh=U[:,2].max()-.032;T=[tree(v,fs)for o in (body,top,belt,lower)for v,fs,e in [geom(o)]]
 P=[]
 for i,t in enumerate(np.linspace(0,1,N)):
  z=z0+(zh-z0)*t;x=ctr[0]-.075-.015*t
  for u in np.linspace(-.5,.5,W):
   xx=x+.028*u
   h=[tt.ray_cast(Vector((xx,ctr[1]-.35,z)),Vector((0,1,0)),.7)[0]for tt in T[:2]]
   h=[a for a in h if a is not None];y=min(a.y for a in h)if h else ctr[1]-.09
   P.append([xx,y-.003-.0012*math.cos(u*math.pi),z])
 P=np.array(P).reshape(N,W,3)
 for _ in range(5):
  Q=P.copy();Q[1:-1]=.55*P[1:-1]+.225*(P[:-2]+P[2:]);P=Q
 V=P.reshape(-1,3);best=(1e12,None,None)
 for it in range(24):
  tt=tree(V,F);ps=[set(tt.overlap(t))for t in T]+[selfpairs(tt,FS)];c=list(map(len,ps))
  if sum(c)<best[0]:best=(sum(c),V.copy(),c)
  if not sum(c):break
  mask=np.zeros((N,W))
  for pp in ps[:4]:
   for a,b in pp:mask.ravel()[list(F[a])]=1
  for a,b in ps[-1]:mask.ravel()[list(F[a])+list(F[b])]=1
  for _ in range(2):
   q=mask.copy();q[1:-1]=np.maximum(q[1:-1],.55*(mask[:-2]+mask[2:]));q[:,1:-1]=np.maximum(q[:,1:-1],.55*(mask[:,:-2]+mask[:,2:]));mask=np.clip(q,0,1)
  V[:,1]-=.0012*mask.ravel()
 _,V,c=best;frames.append(V);rows.append({'frame':f,'body_top_belt_lower_self':c});print(rows[-1],flush=True)
s.frame_set(1);m=bpy.data.meshes.new('Scribe actual vertical sewn cotton placket');m.from_pydata(frames[0].tolist(),[],F);m.update();o=bpy.data.objects.new('Scribe • supported vertical reference placket',m);s.collection.objects.link(o);m.materials.append(seam)
for p in m.polygons:p.use_smooth=True
o.shape_key_add(name='Basis')
for f,V in enumerate(frames[1:],2):
 k=o.shape_key_add(name=f'Native cotton {f:03}');k.data.foreach_set('co',V.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
for fc in o.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'result_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':rows},indent=2))
