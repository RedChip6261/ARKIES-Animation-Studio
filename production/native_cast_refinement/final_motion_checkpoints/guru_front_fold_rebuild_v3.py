import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;src=pathlib.Path(bpy.data.filepath);dest=pathlib.Path(sys.argv[-2]);nframes=int(sys.argv[-1])
o=next(o for o in s.objects if 'Natural gathered front dhoti tuck' in o.name and not o.hide_render);l=next(o for o in s.objects if 'Native coherent Continuous bifurcating tailored dhoti' in o.name and not o.hide_render);body=next(o for o in s.objects if 'Connected CC0 body' in o.name);belt=next(o for o in s.objects if o.name=='Woven continuous sash')
N,W=64,31;F=[(i*W+j,i*W+j+1,(i+1)*W+j+1,(i+1)*W+j)for i in range(N-1)for j in range(W-1)];FS=[set(f)for f in F];rows=[];frames=[]
for f in range(1,nframes+1):
 s.frame_set(f);bpy.context.view_layer.update();Q=geom(l)[0];B=geom(belt)[0];T=[tree(q,g)for ob in (l,body,belt)for q,g,h in [geom(ob)]]
 cx=(B[:,0].min()+B[:,0].max())/2;top=B[:,2].min()-.002;cy=(B[:,1].min()+B[:,1].max())/2
 raw=np.zeros((N,W,3));support=np.zeros((N,W));hits=0
 for i,t in enumerate(np.linspace(0,1,N)):
  # Short centered pleats emerge below belt, widen gently, terminate in rounded diagonal hem.
  width=.082+.024*math.sin(math.pi*t)-.021*t**5
  for j,u in enumerate(np.linspace(-1,1,W)):
   x=cx+u*width/2;z=top-.27*t
   hh=T[0].ray_cast(Vector((x,cy-.45,z)),Vector((0,1,0)),.9)[0]
   if hh is not None: y=hh.y;hits+=1
   else:y=cy-.13
   if t<.12:
    h2=T[2].ray_cast(Vector((x,cy-.45,top+.007)),Vector((0,1,0)),.9)[0]
    if h2 is not None:y=(1-t/.12)*(h2.y+.001)+(t/.12)*y
   support[i,j]=y
   raw[i,j]=[x,y,z]
 # Bridge split legs instead of following ray to back surface; project from actual front neighboring fabric.
 for i in range(N):
  med=np.percentile(support[i],25)
  support[i]=np.minimum(support[i],med+.016)
 y=support.copy()
 for _ in range(12):
  q=y.copy();q[1:-1]=.5*y[1:-1]+.25*(y[:-2]+y[2:]);q[:,1:-1]=.55*q[:,1:-1]+.225*(q[:,:-2]+q[:,2:]);y=q
 # ensure physically outside garment wherever there's a support surface, with natural individual pleats.
 u=np.linspace(-1,1,W);tt=np.linspace(0,1,N)
 y=np.minimum(y,support+.0005)-.004-(.0025+.0035*tt[:,None])*(.5+.5*np.cos(3*np.pi*u[None,:]+.25*np.sin(tt[:,None]*np.pi)))
 raw[:,:,1]=y;v=raw.reshape(-1,3);best=(1e9,None,None)
 for it in range(45):
  tr=tree(v,F);ps=[set(tr.overlap(t))for t in T]+[selfpairs(tr,FS)];c=list(map(len,ps))
  if sum(c)<best[0]:best=(sum(c),v.copy(),c)
  if not sum(c):break
  mask=np.zeros((N,W))
  for p in ps[:3]:
   for a,b in p:mask.ravel()[list(F[a])]=1
  for a,b in ps[-1]:mask.ravel()[list(F[a])+list(F[b])]=1
  for k in range(2):
   q=mask.copy();q[1:-1]=np.maximum(q[1:-1],.6*(mask[:-2]+mask[2:]));q[:,1:-1]=np.maximum(q[:,1:-1],.6*(mask[:,:-2]+mask[:,2:]));mask=np.clip(q,0,1)
  v[:,1]-=.0014*mask.ravel()
 _,v,c=best;frames.append(v)
 d=[T[0].find_nearest(Vector(p))[3]*1000 for p in v[::3]]
 rows.append({'frame':f,'contacts':c,'support_fraction':hits/(N*W),'median_actual_gap_mm':float(np.median(d)),'max_gap_mm':float(max(d))});print(rows[-1],flush=True)
s.frame_set(1);m=bpy.data.meshes.new('Guru supported short folded cotton pleats');m.from_pydata(frames[0].tolist(),[],F);m.update();new=bpy.data.objects.new('Guru • supported native dhoti front fold',m);s.collection.objects.link(new);m.materials.append(bpy.data.materials['Guru reference • undyed handloom cotton']);o.hide_render=True;o.hide_viewport=True
for p in m.polygons:p.use_smooth=True
new.shape_key_add(name='Basis')
for n,w in enumerate(frames[1:],2):
 k=new.shape_key_add(name=f'Native cloth pose {n:03}');k.data.foreach_set('co',w.astype('f').ravel())
 for t,v in ((n-1,0.),(n,1.),(n+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
if len(frames)>1:
 for fc in new.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'candidate_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':rows},indent=2))
