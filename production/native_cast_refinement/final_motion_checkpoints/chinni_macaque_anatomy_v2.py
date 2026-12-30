import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
dest=pathlib.Path(sys.argv[-1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if 'continuous organic' in o.name)
def coords(o):
 M=np.array(o.matrix_world);q=np.array([v.co[:]for v in o.data.vertices]);return q@M[:3,:3].T+M[:3,3]
def setcoords(o,Q):
 I=np.array(o.matrix_world.inverted());o.data.vertices.foreach_set('co',(Q@I[:3,:3].T+I[:3,3]).astype('f').ravel());o.data.update()
# In world dimensions, actual head/muzzle sculpt. Protract rounded primate snout while retaining cheek, skull, neck and existing complete rig.
def face(P):
 Q=P.copy();x,y,z=P.T
 front=np.clip((-y-.014)/.068,0,1);front=front*front*(3-2*front)
 muzzle=np.exp(-((z-.309)/.029)**2)*np.exp(-(x/.055)**4)*front
 jaw=np.exp(-((z-.292)/.027)**2)*front
 Q[:,1]-=.014*muzzle+.003*jaw
 Q[:,0]+=x*(-.105*jaw-.045*np.exp(-((z-.335)/.036)**2)*front)
 # forehead and chin remain curved and merge naturally into neck, no rigid jaw or seams
 Q[:,2]-=.0025*muzzle
 return Q
old=coords(body);Q=face(old);delta=np.zeros_like(old);names={g.index:g.name for g in body.vertex_groups};A=np.array(arm.matrix_world)
factors={'upperarm':.77,'forearm':.80,'palm':.79,'finger':.83,'thigh':.88,'shin':.85,'foot':.82,'clavicle':.89}
for v in body.data.vertices:
 q=old[v.index]
 for g in v.groups:
  name=names[g.group];fac=next((x for k,x in factors.items()if k in name),None)
  if fac is None:continue
  b=arm.data.bones[name];a=np.array(arm.matrix_world@b.head_local);d=np.array(arm.matrix_world@b.tail_local)-a;d/=np.linalg.norm(d);rad=q-a-d*np.dot(q-a,d);delta[v.index]+=(fac-1)*rad*g.weight
# Keep continuous muscle and joint skin transitions; slim juvenile monkey limbs, not human biceps.
Q+=delta
# slightly taper silhouette of abdomen above hips while retaining full chest and skinning.
x,y,z=old.T;Q[:,0]-=.055*x*np.exp(-((z-.153)/.054)**2)*np.exp(-((y-.01)/.11)**2)
setcoords(body,Q)
changes={body.name:{'max_mm':float(np.linalg.norm(Q-old,axis=1).max()*1000),'mesh_verts':len(Q)}}
# Source native facial components remain anatomically attached via shared warp; eyes are lower-height and softer, broad macaque nose instead of red human lips.
for o in s.objects:
 if o.type!='MESH' or o==body:continue
 name=o.name.lower();P=coords(o);Q=face(P)
 if 'glossy eye' in name:
  # retain the original five eye components, but reshape whole aperture and orbital ridge together in three dimensions.
  c=(P.max(0)+P.min(0))/2;d=Q-c
  Q=c+d*np.array([.85,1,.76]);Q[:,1]-=.001
  # replace dark stylized eyebrow pigment with subtler fur brown; leave iris and sclera source colors.
  attr=o.data.color_attributes[0]
  for i in range(5544,6216):
   cc=np.array(attr.data[i].color[:]);cc[:3]=.70*cc[:3]+.30*np.array([.38,.095,.027]);attr.data[i].color=cc
 elif 'rounded ear' in name:
  c=(Q.max(0)+Q.min(0))/2;c[0]=np.sign(c[0])*.058
  Q=c+(Q-c)*np.array([.80,.88,.84]);Q[:,1]+=.002
 elif 'nose and smile' in name:
  # Real broad low triangular nose/nostrils from source shape, quiet mouth line, muted natural nasal tone.
  cn=Q[:342].mean(0);Q[:342]=cn+(Q[:342]-cn)*np.array([.75,1.15,1.35])
  for lo,hi in ((342,646),(646,950)):
   c=Q[lo:hi].mean(0);Q[lo:hi]=c+(Q[lo:hi]-c)*np.array([.84,1.,1.15])
  for lo,hi in ((950,1398),(1398,1846)):
   c=Q[lo:hi].mean(0);Q[lo:hi]=c+(Q[lo:hi]-c)*np.array([.83,1,.80])
  attr=o.data.color_attributes[0]
  for i in range(len(attr.data)):
   col=np.array(attr.data[i].color[:]);target=np.array([.19,.084,.038]) if i<342 else np.array([.055,.024,.014]) if i<950 else np.array([.19,.061,.025]) if i<1398 else np.array([.39,.177,.075])
   col[:3]=.3*col[:3]+.7*target;attr.data[i].color=col
 elif 'swept ember fur' in name or 'cheek fur tufts' in name:
  # The old front fringe reads as a human hairstyle; keep source hidden in file, replace with head-bound short swept fur below.
  o.hide_render=True;o.hide_viewport=True;continue
 else:continue
 setcoords(o,Q);changes[o.name]={'max_mm':float(np.linalg.norm(Q-P,axis=1).max()*1000),'mesh_verts':len(P)}
# Sculpt authored crown/temple/cheek pelt locks directly on actual new native skin, with connected roots embedded into skin.
P=coords(body);F=[list(p.vertices)for p in body.data.polygons];bt=BVHTree.FromPolygons([Vector(v)for v in P],F,all_triangles=False)
verts=[];faces=[];cols=[];root_seats=[]
base_color=np.array([.49,.105,.021]);tip_color=np.array([.72,.235,.052])
# crown role: short orange backward swept crest, not a human cap/fringe. Body fur stays original color.
# anchor guides in same physical metres as the native 42cm cub
spec=[]
for i,(x,y,z) in enumerate([(-.032,-.025,.402),(-.017,-.029,.414),(0,-.022,.420),(.017,-.025,.413),(.033,-.019,.402),(-.032,.005,.403),(-.012,.009,.416),(.013,.011,.415),(.032,.007,.402)]):
 spec.append((np.array([x,y,z]),np.array([x*.18,.68,.48]),.014+(i%3)*.003,.0070,.0035))
for sign in (-1,1):
 for j in range(4):
  spec.append((np.array([sign*(.061+j*.003),-.028+j*.008,.315+j*.005]),np.array([sign*.43,.78,-.26]),.010+j*.0015,.0055,.0026))
for idx,(guide,tan,L,w,h) in enumerate(spec):
 p,no,faceid,dist=bt.find_nearest(Vector(guide));p=np.array(p);n=np.array(no);n/=np.linalg.norm(n)
 # sweep tangentially on the skin and lift the tuft gradually; actual base buried 0.5mm.
 tan=tan-n*np.dot(tan,n);tan/=np.linalg.norm(tan);side=np.cross(n,tan);side/=np.linalg.norm(side);start=p-n*.0007
 # broad root taper, rise2–6mm, asymm crest
 off=len(verts);J=10;K=10
 for j,u in enumerate(np.linspace(0,1,J)):
  c=start+tan*(L*u)+n*(.0005+(.0051 if idx<9 else .0033)*np.sin(np.pi*.75*u)+.0016*u)
  # fit early tuft center on real skin after sweep, preventing floating roots or visible scalp separation
  hit,nn,k,dd=bt.find_nearest(Vector(c));hit=np.array(hit);nn=np.array(nn)
  if j<4:c=hit+nn*(.00015+.0016*u)
  r=max(.00015,w*(1-u)**.85);hh=max(.00010,h*(1-u)**.9)
  for a in np.arange(K)*2*np.pi/K:
   v=c+side*np.cos(a)*r+n*np.sin(a)*hh;verts.append(v.tolist())
   mix=.17+.28*u+.07*np.cos(a);color=(1-mix)*base_color+mix*tip_color;cols.append([*color,1.])
 for j in range(J-1):
  for k in range(K):faces.append([off+j*K+k,off+j*K+(k+1)%K,off+(j+1)*K+(k+1)%K,off+(j+1)*K+k])
 faces.append(list(range(off+K-1,off-1,-1)));faces.append(list(range(off+(J-1)*K,off+J*K)))
 root_seats.append(float(dist)*1000)
mesh=bpy.data.meshes.new('Macaque sculpted tapered orange pelt');mesh.from_pydata(verts,[],faces);mesh.update()
o=bpy.data.objects.new('Chinni • sculpted juvenile macaque pelt tufts',mesh);s.collection.objects.link(o);o.matrix_world=Matrix.Identity(4);mat=body.data.materials[0];mesh.materials.append(mat)
attr=mesh.color_attributes.new(name='ARKIES_sRGB',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',np.asarray(cols,np.float32).ravel())
for p in mesh.polygons:p.use_smooth=True
vg=o.vertex_groups.new(name='head');vg.add(list(range(len(mesh.vertices))),1.,'REPLACE');mod=o.modifiers.new('Native head attachment','ARMATURE');mod.object=arm
# geometry is authored in rest world; all layers remain actual native rigged surfaces. 
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'changed':changes,'new_fur_tufts':len(spec),'fur_vertices':len(verts),'guide_to_actual_skin_mm':root_seats,'source_mesh_preserved':True},indent=2))
