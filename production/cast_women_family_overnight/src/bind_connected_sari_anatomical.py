"""General torso-support and actual skin barycentric blouse binding for native
connected sari candidates. Preserve original independent identity, unchanged
geometry, skeleton and non-garment accessory vertex weights."""
import bpy,numpy as np,json,pathlib,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];old=R/'output'/(role+'_pre_connected_sari_archive');new=R/'output'/role
r0=json.load(open(old/'native.json'));q0=json.load(open(old/'native_blender_QA.json'));r1=json.load(open(new/'native.json'));q1=json.load(open(new/'native_blender_QA.json'))
bpy.ops.wm.open_mainfile(filepath=str(old/(role+'_native.blend')));arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE');names=[x.name for x in arm.data.bones];idx={k:i for i,k in enumerate(names)};saved={};oldp={}
for sec,row in zip(r0['sections'],q0['section_report']):
 obj=bpy.data.objects[row['name']];w=np.zeros((len(obj.data.vertices),len(names)),'f')
 for v in obj.data.vertices:
  for g in v.groups:w[v.index,idx[obj.vertex_groups[g.group].name]]=g.weight
 saved[sec[0]]=w;oldp[sec[0]]=np.array([v.co for v in obj.data.vertices],'f')
bpy.ops.wm.open_mainfile(filepath=str(new/(role+'_native.blend')));arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE');assert [x.name for x in arm.data.bones]==names
bkey=next(k for k in saved if 'integrated CC0' in k);B=oldp[bkey];W=saved[bkey].copy();W0=W.copy()
pel=arm.data.bones['pelvis'].head_local.z;sp=arm.data.bones['spine'].head_local.z;ch=arm.data.bones['chest'].head_local.z;nk=arm.data.bones['neck'].head_local.z;H=r1['design']['height'];z=B[:,2];x=B[:,0]
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def axial(p):
 z=p[:,2];k=sm((z-pel)/max(sp-pel,.01));l=sm((z-sp)/max(ch-sp,.01));w=np.zeros((len(p),len(names)),dtype='f');w[:,idx['pelvis']]=1-k;w[:,idx['spine']]=k*(1-l);w[:,idx['chest']]=k*l;return w
body_axial=axial(B);report={}
for side,ss in [('r',-1),('l',1)]:
 chain=np.array([arm.data.bones[side+'-'+k].head_local for k in ['upperarm','forearm','palm']]+[arm.data.bones[side+'-palm'].tail_local])
 order=np.argsort(chain[:,2]);cx=np.interp(z,chain[order,2],abs(chain[order,0]));sh=chain[0,2]
 # At the actual source's trunk height, the inside of the arm centerline
 # remains far from torso skin. Fade near armpit/shoulder and pelvis.
 alpha=sm((cx-abs(x)-.017*H)/(.040*H))*sm((sh-.012*H-z)/(.07*H))*sm((z-pel+.05*H)/(.055*H));alpha*=np.where(ss*x>=-.025,1,.45)
 ai=[j for j,n in enumerate(names)if n.startswith(side+'-') and any(k in n for k in ['clavicle','upperarm','forearm','palm','finger'])]
 rem=W[:,ai].sum(1)*alpha;W[:,ai]*=(1-alpha)[:,None];W+=body_axial*rem[:,None]
W/=W.sum(1)[:,None];report[bkey]={'binding':'actual arm-centerline classified trunk support; arm contamination removed with smooth shoulder/waist transitions','changed_body_weights':int(np.count_nonzero(np.max(abs(W-W0),axis=1)>1e-8))}
bo=bpy.data.objects[next(row['name']for s,row in zip(r1['sections'],q1['section_report'])if s[0]==bkey)];bo.data.calc_loop_triangles();F=np.array([list(t.vertices)for t in bo.data.loop_triangles],dtype='i');bvh=BVHTree.FromPolygons(B.tolist(),F.tolist(),all_triangles=True,epsilon=0)
def bary(p,a,b,c):
 d0=b-a;d1=c-a;d2=p-a;d00=np.dot(d0,d0);d01=np.dot(d0,d1);d11=np.dot(d1,d1);d20=np.dot(d2,d0);d21=np.dot(d2,d1);den=d00*d11-d01*d01
 if abs(den)<1e-15:return np.array([1/3]*3)
 v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den;z=np.clip([1-v-w,v,w],0,1);return z/z.sum()
for sec,row in zip(r1['sections'],q1['section_report']):
 key=sec[0];obj=bpy.data.objects[row['name']];p=np.array([v.co for v in obj.data.vertices],'f')
 if key==bkey:assert np.array_equal(p,oldp[key]);w=W
 elif key.startswith('Wardrobe • connected native woven'):
  sn=next(k for k in saved if 'continuous axial quad skirt' in k);d=next(k for k in saved if 'single continuous shoulder-to-back' in k);n=r1['garment']['connected_wrap_skin_bind_ranges']['skirt_vertices'];w=np.concatenate([saved[sn],axial(p[n:])],axis=0);assert len(w)==len(p);report[key]={'binding':'native original skirt topology support; continuous upper pallu pelvis/spine/chest anatomical support; shared native seam'}
 elif 'fitted choli' in key:
  assert np.array_equal(p,oldp[key]);w=np.zeros((len(p),len(names)),dtype='f')
  for i,pp in enumerate(p):
   q,no,fi,dist=bvh.find_nearest(Vector(pp));a,b,c=F[fi];w[i]=bary(np.array(q),B[a],B[b],B[c])@W[[a,b,c]]
  w/=w.sum(1)[:,None];report[key]={'binding':'barycentric actual native body surface support'}
 else:assert key in saved and np.array_equal(p,oldp[key]),key;w=saved[key];report[key]={'binding':'original exact native support'}
 obj.vertex_groups.clear()
 for j,k in enumerate(names):
  ii=np.flatnonzero(w[:,j]>1e-7)
  if len(ii):
   vg=obj.vertex_groups.new(name=k)
   for i in ii:vg.add([int(i)],float(w[i,j]),'REPLACE')
 sums=w.sum(1);assert np.max(abs(sums-1))<2e-6,(key,sums.min(),sums.max());report[key].update({'groups':len(obj.vertex_groups),'min_weight_sum':float(sums.min()),'max_weight_sum':float(sums.max())})
deps=bpy.context.evaluated_depsgraph_get();err=0.
for row in q1['section_report']:
 obj=bpy.data.objects[row['name']];q=np.asarray([v.co for v in obj.evaluated_get(deps).data.vertices]);p=np.asarray([v.co for v in obj.data.vertices]);err=max(err,float(np.max(np.linalg.norm(q-p,axis=1))))
rep={'role':role,'selected_geometry_sha':r1['geometrySHA'],'source_geometry_sha':r0['geometrySHA'],'actual_rest_max_error_m':err,'support':report};json.dump(rep,open(new/'connected_sari_native_weights_QA.json','w'),indent=2);q1['rigging']['connected_sari_weight_transfer']=rep;json.dump(q1,open(new/'native_blender_QA.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(new/(role+'_native.blend')),compress=True);print(rep,flush=True)
