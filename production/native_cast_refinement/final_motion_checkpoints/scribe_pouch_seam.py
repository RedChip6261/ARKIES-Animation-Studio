import bpy,numpy as np,sys,pathlib,math,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;src=pathlib.Path(bpy.data.filepath);dest=pathlib.Path(sys.argv[-1]);pouch=next(o for o in s.objects if not o.hide_render and 'scribe sewn hanging document pouch'in o.name.lower());flap=next(o for o in s.objects if not o.hide_render and 'scribe real folded satchel flap'in o.name.lower());old=[o for o in s.objects if not o.hide_render and 'scribe real hanging pouch strap'in o.name.lower()]
obs=[next(o for o in s.objects if not o.hide_render and k in o.name.lower())for k in ['connected cc0 body','continuous fitted torso','woven continuous sash','native coherent continuous bifurcating tailored dhoti']]
# Preserve rigid pelvis attachment and original geometry, small physical clearance relative to source.
for o in (pouch,flap):
 d=o.matrix_world.to_3x3().inverted()@Vector((0,-.004,0))
 for v in o.data.vertices:v.co+=d
for o in old:o.hide_render=True;o.hide_viewport=True
S,K=17,12;F=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j)for i in range(S-1)for j in range(K)];F+=[tuple(range(K-1,-1,-1)),tuple((S-1)*K+np.arange(K))];FS=[set(x)for x in F]
poses=[[],[]];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();G=[geom(o)for o in obs+[pouch,flap]];T=[tree(v,fs)for v,fs,e in G];P=G[4][0];B=G[2][0];cx=(P[:,0].max()+P[:,0].min())/2;zp=P[:,2].max()-.006;zb=B[:,2].max()-.013;rr=[]
 for i,sg in enumerate((-1,1)):
  x=cx+sg*.028
  def front(T,p):
   h=T.ray_cast(Vector((x,p[1]-.20,p[2])),Vector((0,1,0)),.40)[0]
   return np.array(h if h is not None else T.find_nearest(Vector(p))[0])
  a=front(T[2],[x,B[:,1].min(),zb]);b=front(T[4],[x,P[:,1].min(),zp])
  # End centers gently embed 0.9mm at actual sewn attachment so the straps cannot float.
  a[1]+=.0008;b[1]+=.0008
  X=[]
  for t in np.linspace(0,1,S):
   c=(1-t)*a+t*b;c[1]-=.005*math.sin(math.pi*t)
   v=(b-a);v/=np.linalg.norm(v)+1e-10
   n=np.cross(v,[1,0,0]);n/=np.linalg.norm(n)+1e-10
   for ang in np.arange(K)*2*math.pi/K:X.append(c+[.0065*math.cos(ang),0,0]+n*.0019*math.sin(ang))
  X=np.array(X);poses[i].append(X);T0=tree(X,F)
  rr.append({'body_top_lower_self':[len(T0.overlap(T[k]))for k in (0,1,3)]+[len(selfpairs(T0,FS))],'belt_pouch_join':[len(T0.overlap(T[k]))for k in (2,4)],'seam_gap_mm':[float(min(T[k].find_nearest(Vector(q))[3]for q in X[::2])*1000)for k in (2,4)]})
 row={'frame':f,'pouch_flap_contacts':[sum(len(T[i].overlap(T[k]))for i in (4,5))for k in range(4)],'straps':rr,'pouch_flap_self':[len(selfpairs(T[i],[set(a)for a in G[i][1]]))for i in (4,5)]};rows.append(row);print(row,flush=True)
m0=old[0].data.materials[0]
for i,ps in enumerate(poses):
 m=bpy.data.meshes.new(f'Scribe sewn loop {i}');m.from_pydata(ps[0].tolist(),[],F);m.update();m.materials.append(m0);o=bpy.data.objects.new(f'Scribe • supported pouch belt loop {i}',m);s.collection.objects.link(o);o.shape_key_add(name='Basis')
 for f,V in enumerate(ps[1:],2):
  k=o.shape_key_add(name=f'Native loop {f:03}');k.data.foreach_set('co',V.astype('f').ravel())
  for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
  k.value=0
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'result_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':rows},indent=2))
