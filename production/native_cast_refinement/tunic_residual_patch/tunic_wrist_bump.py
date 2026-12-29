"""Natural localized wrist articulation prevents actual finger/cloth contact.
Smooth cosine timing; no skin or cloth hidden, verify all frames after reopening."""
import bpy,numpy as np,sys,pathlib,json,math,re,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in s.objects if o.type=='MESH'and ('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
pants,tunic,hem=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('layer_0','layer_1','hem')]
norm=lambda n:re.sub('[^a-z0-9]','',n.lower());bone=next(b for b in arm.pose.bones if norm(b.name)==a[2]);axis=a[3];amp=float(a[4]);centers=[float(x)for x in a[5].split(',')];width=float(a[6]);rows=[]
original={}
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();original[f]=bone.matrix.copy()
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();base=original[f];d=min(abs(f-c)for c in centers);angle=amp*(.5+.5*math.cos(math.pi*d/width))if d<width else 0
 if angle:
  M=base@Matrix.Rotation(math.radians(angle),4,axis);M.translation=base.translation;bone.matrix=M;bone.rotation_mode='QUATERNION';bone.keyframe_insert('location',frame=f);bone.keyframe_insert('rotation_quaternion',frame=f);bone.keyframe_insert('scale',frame=f)
 else:
  # insert endpoints/rest keys so that target gesture is held at the exact
  # native neutral outside the bump. No accidental hold of a modified key.
  bone.matrix=base;bone.rotation_mode='QUATERNION';bone.keyframe_insert('location',frame=f);bone.keyframe_insert('rotation_quaternion',frame=f);bone.keyframe_insert('scale',frame=f)
 bpy.context.view_layer.update();ds={k:geom(o)for k,o in dict(body=body,pants=pants,tunic=tunic,hem=hem).items()};ts={k:tree(v,F)for k,(v,F,e)in ds.items()};p={x+'/'+y:len(ts[x].overlap(ts[y]))for x,y in [('pants','body'),('tunic','body'),('tunic','pants'),('hem','body'),('hem','pants')]};p.update({x+'/self':len(selfpairs(ts[x],[set(y)for y in ds[x][1]]))for x in ('pants','tunic')})
 r={'frame':f,'angle':angle,'contacts':p};rows.append(r);print(r,flush=True)
s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
out.write_text(json.dumps({'frames':rows,'scope':'native wrist/finger articulation and lower contacts'},indent=2))
