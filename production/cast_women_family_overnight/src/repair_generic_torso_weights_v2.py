"""Remove false right-arm skin influences from the actual collision-located
torso faces, with geodesic blend, then transfer matching blouse skin weights."""
import bpy,numpy as np,json,pathlib,shutil,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];src=R/'output'/(role+'_reach_weight_trial');name=role+'_reach_torso_weight_v2';o=R/'output'/name;o.mkdir(exist_ok=True)
for p in ['geometry.npz','native.json','native_blender_QA.json']:shutil.copy2(src/p,o/p)
rec=json.load(open(o/'native.json'));rec['role']=name;json.dump(rec,open(o/'native.json','w'),indent=1);QA=json.load(open(o/'native_blender_QA.json'));QA['role']=name;loc=json.load(open(src/'reach_residual_locations.json'))
bpy.ops.wm.open_mainfile(filepath=str(src/(role+'_reach_weight_trial_native.blend')));scene=bpy.context.scene;arm=next(x for x in scene.objects if x.type=='ARMATURE')
objs=[bpy.data.objects[x['name']]for x in QA['section_report']];body=next(x for x in objs if 'integrated CC0' in x.name);B=np.asarray([v.co for v in body.data.vertices],dtype='f');body.data.calc_loop_triangles();F=np.array([list(x.vertices)for x in body.data.loop_triangles],dtype='i');bvh=BVHTree.FromPolygons(B.tolist(),F.tolist(),all_triangles=True,epsilon=0)
names=[x.name for x in arm.data.bones];lookup={n:i for i,n in enumerate(names)};W=np.zeros((len(B),len(names)),dtype='f')
for v in body.data.vertices:
 for g in v.groups:W[v.index,lookup[body.vertex_groups[g.group].name]]=g.weight
Q=W.copy();adj=[set()for _ in B]
for e in body.data.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
core={i for k,vs in loc.items()if 'integrated CC0' in k for x in vs for pan in x['vertices']for i in pan};visited=set();front=set(core);dist={}
for l in range(6):
 for i in front:dist[i]=l
 visited|=front;front=set.union(front,*[adj[i]for i in front])-visited
# Check actual source indices belong to torso, not arm: narrow spatial
# boundaries exclude wrist/digits or shoulder. Blend across a native mesh graph.
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
for i,dd in dist.items():
 x,y,z=B[i]
 if abs(x)>abs(float(arm.data.bones['r-upperarm'].head_local.x))*.98 or z>arm.data.bones['r-upperarm'].head_local.z+.02 or z<arm.data.bones['pelvis'].head_local.z-.09:continue
 alpha=[1,1,.95,.72,.42,.16][dd]
 ids=[j for j,n in enumerate(names)if n.startswith('r-')and any(k in n for k in ['clavicle','upperarm','forearm','palm','finger'])]
 removed=float(Q[i,ids].sum()*alpha);Q[i,ids]*=1-alpha
 sp=arm.data.bones['spine'].head_local.z;ch=arm.data.bones['chest'].head_local.z;pel=arm.data.bones['pelvis'].head_local.z;k=smooth((z-pel)/max(sp-pel,.01));l=smooth((z-sp)/max(ch-sp,.01))
 Q[i,lookup['pelvis']]+=removed*(1-k);Q[i,lookup['spine']]+=removed*k*(1-l);Q[i,lookup['chest']]+=removed*k*l
Q/=Q.sum(1)[:,None]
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
report={'body':{'native_collision_vertices':len(core),'smooth_geodesic_vertices':len(visited),'actual_changed_vertex_weights':int(np.count_nonzero(np.max(abs(Q-W),axis=1)>1e-8)),**apply(body,Q)}}
for obj in objs:
 if 'fitted choli' in obj.name:
  pts=np.array([v.co for v in obj.data.vertices]);weights=np.zeros((len(pts),len(names)),dtype='f')
  for i,p in enumerate(pts):
   q,no,id,dist=bvh.find_nearest(Vector(p));a,b,c=F[id];weights[i]=bary(np.array(q),B[a],B[b],B[c])@Q[[a,b,c]]
  weights/=weights.sum(1)[:,None];report[obj.name]={'binding':'updated actual closest body triangle support',**apply(obj,weights)}
deps=bpy.context.evaluated_depsgraph_get();restmax=0.
for obj in objs:
 ev=obj.evaluated_get(deps);q=np.asarray([v.co for v in ev.data.vertices]);orig=np.asarray([v.co for v in obj.data.vertices]);restmax=max(restmax,float(np.max(np.linalg.norm(q-orig,axis=1))))
rep={'role':name,'source_geometry_sha':rec['geometrySHA'],'rest_max_deviation_m':restmax,'weights':report,'unmodified_native_vertex_positions':True};json.dump(rep,open(o/'reach_torso_reweight_QA.json','w'),indent=2);json.dump(QA,open(o/'native_blender_QA.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(o/(name+'_native.blend')),compress=True);print(rep,flush=True)
