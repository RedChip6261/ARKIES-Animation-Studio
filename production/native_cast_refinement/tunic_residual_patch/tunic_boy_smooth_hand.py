"""Actual native hand/thumb joint correction preserving lower cloth and gait.
Short smooth contact-avoidance curve repeats with original 24-frame gait cycle."""
import bpy,numpy as np,sys,pathlib,json,math,re,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in s.objects if o.type=='MESH'and ('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())));pants,tunic,hem=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('layer_0','layer_1','hem')]
norm=lambda n:re.sub('[^a-z0-9]','',n.lower());bones=[next(b for b in arm.pose.bones if norm(b.name)==n)for n in ['rhand','rfinger11']]
# Original exact poses captured before writing animation curves.
base={}
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();base[f]=[b.matrix_basis.copy()for b in bones]
# Smooth bounded articulations. Only three truly intersecting poses altered
# at their verified angles; neighboring frames use half-amplitude ease.
keys={1:(-2,-6),2:(0,0),20:(0,0),21:(-4,-6),22:(-8,-12),23:(-4,-20),24:(-4,-12)}
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();phase=(f-1)%24+1;angles=keys.get(phase,(0,0))
 for b,m,x,axis in zip(bones,base[f],angles,('X','Z')):
  b.matrix_basis=m@Matrix.Rotation(math.radians(x),4,axis);b.rotation_mode='QUATERNION';b.keyframe_insert('location',frame=f);b.keyframe_insert('rotation_quaternion',frame=f);b.keyframe_insert('scale',frame=f)
 bpy.context.view_layer.update();ds={k:geom(o)for k,o in dict(body=body,pants=pants,tunic=tunic,hem=hem).items()};ts={k:tree(v,F)for k,(v,F,e)in ds.items()};p={x+'/'+y:len(ts[x].overlap(ts[y]))for x,y in [('pants','body'),('tunic','body'),('tunic','pants'),('hem','body'),('hem','pants')]};p.update({x+'/self':len(selfpairs(ts[x],[set(y)for y in ds[x][1]]))for x in ('pants','tunic')})
 r={'frame':f,'hand_x_thumb_z_deg':angles,'contacts':p};rows.append(r);print(r,flush=True)
s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
out.write_text(json.dumps({'frames':rows,'scope':'native hand joint relaxation, lower cloth contact categories'},indent=2))
