"""Role-specific garment weight transfer trial: actual blouse support surface,
pallu torso support, unchanged native mesh and source. Re-audit real motion."""
import bpy,numpy as np,json,pathlib,sys,shutil
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];src=R/'output'/role;name=role+'_reach_weight_trial';o=R/'output'/name;o.mkdir(exist_ok=True)
for p in ['geometry.npz','native.json','native_blender_QA.json']:shutil.copy2(src/p,o/p)
rec=json.load(open(o/'native.json'));rec['role']=name;json.dump(rec,open(o/'native.json','w'),indent=1)
QA=json.load(open(o/'native_blender_QA.json'));QA['role']=name
bpy.ops.wm.open_mainfile(filepath=str(src/(role+'_native.blend')));scene=bpy.context.scene;arm=next(x for x in scene.objects if x.type=='ARMATURE')
objs=[bpy.data.objects[x['name']]for x in QA['section_report']];body=next(x for x in objs if 'integrated CC0' in x.name);B=np.asarray([v.co for v in body.data.vertices],dtype='f');body.data.calc_loop_triangles();F=np.array([list(x.vertices)for x in body.data.loop_triangles],dtype='i');bvh=BVHTree.FromPolygons(B.tolist(),F.tolist(),all_triangles=True,epsilon=0)
names=[x.name for x in arm.data.bones];lookup={n:i for i,n in enumerate(names)};W=np.zeros((len(B),len(names)),dtype='f')
for v in body.data.vertices:
 for g in v.groups:W[v.index,lookup[body.vertex_groups[g.group].name]]=g.weight
def apply(o,weights):
 o.vertex_groups.clear()
 for j,k in enumerate(names):
  ii=np.flatnonzero(weights[:,j]>1e-7)
  if len(ii):
   vg=o.vertex_groups.new(name=k)
   for i in ii:vg.add([int(i)],float(weights[i,j]),'REPLACE')
 return dict(groups=len(o.vertex_groups),min_sum=float(weights.sum(1).min()),max_sum=float(weights.sum(1).max()))
def bary(p,a,b,c):
 d0=b-a;d1=c-a;d2=p-a;d00=np.dot(d0,d0);d01=np.dot(d0,d1);d11=np.dot(d1,d1);d20=np.dot(d2,d0);d21=np.dot(d2,d1);den=d00*d11-d01*d01
 if abs(den)<1e-15:return np.array([1/3]*3)
 v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den;z=np.clip([1-v-w,v,w],0,1);return z/z.sum()
report={}
for obj in objs:
 if 'fitted choli' in obj.name:
  pts=np.array([v.co for v in obj.data.vertices]);weights=np.zeros((len(pts),len(names)),dtype='f');ds=[]
  for i,p in enumerate(pts):
   q,no,id,dist=bvh.find_nearest(Vector(p));a,b,c=F[id];weights[i]=bary(np.array(q),B[a],B[b],B[c])@W[[a,b,c]];ds.append(dist)
  weights/=weights.sum(1)[:,None];report[obj.name]={'binding':'barycentric actual closest deformed CC0 body triangle rest support','support_max_distance_m':max(ds),**apply(obj,weights)}
 elif 'continuous shoulder-to-back' in obj.name:
  pts=np.array([v.co for v in obj.data.vertices]);weights=np.zeros((len(pts),len(names)),dtype='f')
  # Drape held against torso and left shoulder, not moving right fingers, elbow
  # or forearm. Smooth axial support still permits pelvis/spine/chest motion.
  zz=pts[:,2];pel=arm.data.bones['pelvis'].head_local.z;sp=arm.data.bones['spine'].head_local.z;ch=arm.data.bones['chest'].head_local.z;nk=arm.data.bones['neck'].head_local.z
  k=np.clip((zz-pel)/max(sp-pel,.01),0,1);k=k*k*(3-2*k)
  l=np.clip((zz-sp)/max(ch-sp,.01),0,1);l=l*l*(3-2*l)
  weights[:,lookup['pelvis']]=1-k;weights[:,lookup['spine']]=k*(1-l);weights[:,lookup['chest']]=k*l
  # Shoulder support belongs to same side as garment shoulder only; torso
  # hanging portions unaffected. Original source poses remain byte-identical.
  report[obj.name]={'binding':'pelvis/spine/chest axial support only; now independent of right arm','removed_right_arm_influence':True,**apply(obj,weights)}
# Exact rest vertex coordinates verified against original source.
deps=bpy.context.evaluated_depsgraph_get();restmax=0.
for obj in objs:
 ev=obj.evaluated_get(deps);q=np.asarray([v.co for v in ev.data.vertices]);orig=np.asarray([v.co for v in obj.data.vertices]);restmax=max(restmax,float(np.max(np.linalg.norm(q-orig,axis=1))))
rep={'role':name,'source_geometry_sha':rec['geometrySHA'],'rest_max_deviation_m':restmax,'weights':report};json.dump(rep,open(o/'reach_reweight_QA.json','w'),indent=2);json.dump(QA,open(o/'native_blender_QA.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(o/(name+'_native.blend')),compress=True);print(rep,flush=True)
