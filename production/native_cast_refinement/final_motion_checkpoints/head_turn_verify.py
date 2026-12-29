import bpy,numpy as np,sys,pathlib,json,math
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');head=next(b for b in arm.pose.bones if b.name.lower()=='head');objects=[o for o in s.objects if 'sunforge'in o.name.lower() and o.type=='MESH' and not o.hide_render and len(o.vertex_groups)==1]
s.frame_set(1);bpy.context.view_layer.update();orig=head.matrix_basis.copy()
def sample():
 M=np.array((arm.matrix_world@head.matrix).inverted());return {o.name:geom(o)[0]@M[:3,:3].T+M[:3,3]for o in objects}
base=sample();rows=[]
for angle in (-25,-15,0,15,25):
 head.matrix_basis=orig@Matrix.Rotation(math.radians(angle),4,'Z');bpy.context.view_layer.update();q=sample();r={n:float(np.linalg.norm(q[n]-base[n],axis=1).max()*1000)for n in q};rows.append({'angle':angle,'max_head_local_drift_mm':max(r.values()),'by_object':r});print(rows[-1],flush=True)
head.matrix_basis=orig;bpy.context.view_layer.update();out.write_text(json.dumps(rows,indent=2))
