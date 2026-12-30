import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
dest=pathlib.Path(sys.argv[-1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if 'continuous organic' in o.name)
s.frame_set(1);bpy.context.view_layer.update()
def coords(o):
 M=np.array(o.matrix_world);V=np.array([v.co[:]for v in o.data.vertices]);return V@M[:3,:3].T+M[:3,3]
def put(o,k,Q):
 I=np.array(o.matrix_world.inverted());k.data.foreach_set('co',(Q@I[:3,:3].T+I[:3,3]).astype('f').ravel())
B=coords(body);F=[list(p.vertices)for p in body.data.polygons];bt=BVHTree.FromPolygons([Vector(v)for v in B],F,all_triangles=False)
# Native eyes have independent sclera/iris/lid parts. Collapse the visible aperture toward continuous closed-lid curve, leaving the eyebrow unchanged.
# All deformed eye surfaces sit on actual head skin, rather than floating when blink closes.
blink_keys=[];expr=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render or 'glossy eye'not in o.name:continue
 P=coords(o);Q=P.copy();x=P[:5544,0];center=(x.min()+x.max())/2;half=(x.max()-x.min())/2;zline=np.median(P[:3612,2])+.0008
 # horizontal lid closure slight arch, iris and sclera collapse behind skin, upper/lower lid paint stays as a narrow dark line.
 ztarget=zline+.0018*(1-((x-center)/half)**2)
 Q[:5544,2]=ztarget+(P[:5544,2]-ztarget)*.045
 for i,p in enumerate(Q[:5544]):
  hit,no,fi,d=bt.ray_cast(Vector((p[0],-.22,p[2])),Vector((0,1,0)),.4)
  if hit is not None:
   Q[i,1]=hit.y+(.00035 if i<3612 else -0.00065)
 o.shape_key_add(name='Basis');k=o.shape_key_add(name='blink');put(o,k,Q);blink_keys.append(k);expr.append({'object':o.name,'blink_original_height_mm':float(np.ptp(P[:5544,2])*1000),'blink_closed_height_mm':float(np.ptp(Q[:5544,2])*1000),'max_delta_mm':float(np.linalg.norm(Q-P,axis=1).max()*1000)})
# Subtle smile/concern sculpt target moves the connected face and native mouth overlay together.
nose=next(o for o in s.objects if 'nose and smile'in o.name.lower())
mkeys=[]
for o in (body,nose):
 X=coords(o);o.shape_key_add(name='Basis')
 for key,sign in (('Warm smile',1),('Concern',-1)):
  Q=X.copy();x,y,z=X.T
  w=np.exp(-((z-.284)/.013)**2)*np.exp(-((np.abs(x)-.018)/.016)**2)*np.clip((-y-.075)/.04,0,1)
  Q[:,2]+=sign*.0022*w;Q[:,1]-=.0006*w
  k=o.shape_key_add(name=key);put(o,k,Q);mkeys.append((key,k))
# Real native quaternion performance: one quiet look toward sound, curious head tilt, blink, tail curl responds. Feet stay planted.
def pose(name,keys):
 b=arm.pose.bones[name];b.rotation_mode='QUATERNION'
 for fr,x,y,z in keys:
  q=Euler(tuple(math.radians(a)for a in (x,y,z)),'XYZ').to_quaternion();b.rotation_quaternion=q;b.keyframe_insert('rotation_quaternion',frame=fr)
pose('head',[(1,0,0,0),(9,-1,-5,4),(18,0,12,-9),(28,2,17,-12),(38,-1,4,-4),(49,0,0,0)])
for i in range(9):
 scale=.55+.055*i;pose(f'tail-{i}',[(1,0,0,0),(12,0,2.8*scale,3*scale),(24,0,-2.0*scale,-3.5*scale),(36,0,1.5*scale,2.3*scale),(49,0,0,0)])
for k in blink_keys:
 for fr,val in ((1,0),(13,0),(15,1),(17,0),(33,0),(35,1),(37,0),(49,0)):
  k.value=val;k.keyframe_insert('value',frame=fr)
for name,k in mkeys:
 for fr,val in ((1,0),(8,0),(20,.65 if name=='Concern' else 0),(27,.30 if name=='Concern'else .15),(37,.0 if name=='Concern'else .70),(49,0)):
  k.value=val;k.keyframe_insert('value',frame=fr)
for o in s.objects:
 if o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.animation_data and o.data.shape_keys.animation_data.action:
  for f in o.data.shape_keys.animation_data.action.fcurves:
   for k in f.keyframe_points:k.interpolation='LINEAR'
s.render.fps=24;s.frame_start=1;s.frame_end=49;s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'blink_keys':expr,'frames':49,'fps':24,'action':'curious look, two blinks, subtle expression, tail sway; no locomotion claim'},indent=2))
