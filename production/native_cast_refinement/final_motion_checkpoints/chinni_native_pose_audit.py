import bpy,numpy as np,sys,pathlib,json,math,hashlib
from mathutils import Matrix,Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
out=pathlib.Path(sys.argv[-1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');head=arm.pose.bones['head'];body=next(o for o in s.objects if 'continuous organic' in o.name);objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render and o!=body and any(g.name=='head'for g in o.vertex_groups)];s.frame_set(1);bpy.context.view_layer.update();orig=head.matrix_basis.copy()
def sample():
 M=np.array((arm.matrix_world@head.matrix).inverted());q={o.name:geom(o)[0]@M[:3,:3].T+M[:3,3]for o in objs};v,f,e=geom(body);return q,len(selfpairs(tree(v,f),[set(x)for x in f])),float(np.ptp(v,axis=0)[2])
base,_,_=sample();rows=[]
for angle in (-25,-15,0,15,25):
 head.matrix_basis=orig@Matrix.Rotation(math.radians(angle),4,'Z');bpy.context.view_layer.update();q,c,h=sample();dr={n:float(np.linalg.norm(q[n]-base[n],axis=1).max()*1000)for n in q};rows.append({'angle':angle,'max_head_attachment_drift_mm':max(dr.values()),'body_self_pairs':c,'body_height_mm':h*1000,'by_object':dr});print(rows[-1],flush=True)
head.matrix_basis=orig;bpy.context.view_layer.update();out.write_text(json.dumps({'native_sha':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'poses':rows,'head_bound_objects':len(objs)},indent=2))
