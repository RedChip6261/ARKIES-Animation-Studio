import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
dest=pathlib.Path(sys.argv[-1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if 'continuous organic'in o.name)
s.frame_set(1);bpy.context.view_layer.update()
def world(o,data):
 M=np.array(o.matrix_world);P=np.array([v.co[:]for v in data]);return P@M[:3,:3].T+M[:3,3]
def local(o,Q):
 I=np.array(o.matrix_world.inverted());return Q@I[:3,:3].T+I[:3,3]
B=world(body,body.data.vertices);F=[list(p.vertices)for p in body.data.polygons];bt=BVHTree.FromPolygons([Vector(v)for v in B],F,all_triangles=False)
eyes=[o for o in s.objects if 'glossy eye'in o.name]
for o in eyes:
 keys=o.data.shape_keys.key_blocks;P=world(o,keys['Basis'].data);Q=world(o,keys['blink'].data)
 # At full close, all aperture geometry is inside actual skin; a sewn narrow 3D lid ridge provides the visible continuous dark line.
 for i,p in enumerate(Q[:5544]):
  hit,no,fi,d=bt.ray_cast(Vector((p[0],-.22,p[2])),Vector((0,1,0)),.4)
  if hit is not None:Q[i,1]=hit.y+.0012
 keys['blink'].data.foreach_set('co',local(o,Q).astype('f').ravel());o.data.update()
 x=P[:5544,0];c=(x.min()+x.max())/2;hw=(x.max()-x.min())/2*.81;zline=np.median(P[:3612,2])+.0008
 verts=[];closed=[];faces=[];N=28;K=8
 for j,u in enumerate(np.linspace(-1,1,N)):
  xx=c+u*hw;zz=zline+.0018*(1-u*u);hit,no,fi,d=bt.ray_cast(Vector((xx,-.22,zz)),Vector((0,1,0)),.4);assert hit is not None
  rad=max(.00012,.00060*(1-u*u)**.38)
  for t in np.arange(K)*2*np.pi/K:
   q=np.array([xx,hit.y-.00022+rad*np.cos(t)*.55,zz+rad*np.sin(t)]);closed.append(q.tolist());q[1]+=.0025;verts.append(q.tolist())
 for j in range(N-1):
  for i in range(K):faces.append([j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i])
 faces+=[list(range(K-1,-1,-1)),list(range((N-1)*K,N*K))]
 m=bpy.data.meshes.new('Native eyelid closed ridge');m.from_pydata(verts,[],faces);m.update();r=bpy.data.objects.new('Chinni • anatomical closed lid '+('L'if c>0 else 'R'),m);s.collection.objects.link(r);mat=bpy.data.materials.new('Macaque eyelid dark auburn');mat.diffuse_color=(.075,.027,.014,1);m.materials.append(mat)
 for p in m.polygons:p.use_smooth=True
 vg=r.vertex_groups.new(name='head');vg.add(list(range(len(verts))),1.,'REPLACE');mod=r.modifiers.new('Native head attachment','ARMATURE');mod.object=arm
 r.shape_key_add(name='Basis');k=r.shape_key_add(name='blink');k.data.foreach_set('co',np.array(closed,np.float32).ravel())
 for f,val in ((1,0),(13,0),(14,.1),(15,1),(16,.1),(17,0),(33,0),(34,.1),(35,1),(36,.1),(37,0),(49,0)):
  k.value=val;k.keyframe_insert('value',frame=f)
 for fc in r.data.shape_keys.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'new_lids':2,'lid_vertices_each':224,'source_eye_geometry_collapsed_below_skin':True,'head_bound':True},indent=2))
