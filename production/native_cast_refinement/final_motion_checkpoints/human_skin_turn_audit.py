import bpy,numpy as np,sys,json,math,pathlib
from mathutils import Matrix
s=bpy.context.scene;a=next(o for o in s.objects if o.type=='ARMATURE');head=next(b for b in a.pose.bones if b.name.lower()=='head')
body=next(o for o in s.objects if o.type=='MESH' and ('integrated' in o.name.lower() or 'connected cc0 body' in o.name.lower() or o.name.startswith('10 • Sculpt')))
features=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o!=body and (o.name.startswith(('Face •','Hair •','Sunforge •')) or (len(o.vertex_groups)==1 and min((o.matrix_world@v.co).z for v in o.data.vertices)> (a.matrix_world@head.bone.head_local).z-.10))]
mouth=next((o for o in features if 'mouth' in o.name.lower()),None)
def coords(o):return np.array([o.matrix_world@v.co for v in o.data.vertices])
v=coords(body);zlim=coords(mouth)[:,2].min() if mouth else (a.matrix_world@head.bone.head_local).z-.20*head.bone.length;ids=np.where(v[:,2]>=zlim)[0]
# Face includes whole cranium down to lowest visible native mouth feature.
groups=[(body,ids)]+[(o,np.arange(len(o.data.vertices))) for o in features]
def weights(o,ids):
 g=o.vertex_groups.get(head.name);return np.array([next((x.weight for x in o.data.vertices[i].groups if g and x.group==g.index),0) for i in ids])
rows={}
for o,i in groups:
 w=weights(o,i);rows[o.name]={'n':len(i),'min_head_weight':float(w.min()),'below_99':int((w<.99).sum())}
s.frame_set(1);bpy.context.view_layer.update();orig=head.matrix_basis.copy()
def snapshot():
 M=np.array((a.matrix_world@head.matrix).inverted());dg=bpy.context.evaluated_depsgraph_get()
 r={}
 for o,i in groups:
  ev=o.evaluated_get(dg);me=ev.to_mesh();v=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)[i];W=np.array(ev.matrix_world);r[o.name]=(v@W[:3,:3].T+W[:3,3])@M[:3,:3].T+M[:3,3];ev.to_mesh_clear()
 return r
base=snapshot()
for label,x,z in [('left',0,-25),('right',0,25),('yaw_tilt',15,25),('reverse_yaw_tilt',-15,-25)]:
 head.matrix_basis=orig@Matrix.Rotation(math.radians(z),4,'Z')@Matrix.Rotation(math.radians(x),4,'X');bpy.context.view_layer.update();snap=snapshot()
 for n in base:rows[n][label+'_max_mm']=float(np.linalg.norm(snap[n]-base[n],axis=1).max()*1000)
head.matrix_basis=orig;bpy.context.view_layer.update()
pathlib.Path(sys.argv[-1]).write_text(json.dumps({'source':bpy.data.filepath,'mouth_min_z':float(zlim),'rows':rows},indent=2))
