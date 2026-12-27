"""Measured native fixed-length hand articulation test; body mesh evaluated on
 every frame. No external models or weapon tests; not episode motion approval."""
import bpy,numpy as np,json,pathlib,sys,math
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];role=args[0];strength=float(args[1])if len(args)>1 else .22;R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;rec=json.load(open(o/'native.json'));P=np.load(o/'geometry.npz')['p'];QA=json.load(open(o/'native_blender_QA.json'))
bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_native.blend')));scene=bpy.context.scene;arm=next(x for x in scene.objects if x.type=='ARMATURE');arm.hide_set(False);scene.render.fps=24;scene.frame_start=1;scene.frame_end=24
pairs=[]
for s,r in zip(rec['sections'],QA['section_report']):
 name,start,n,*_=s;ob=bpy.data.objects[r['name']];p=np.array([v.co for v in ob.data.vertices],dtype='f');assert np.max(np.linalg.norm(p-P[start:start+n],axis=1))<1e-6,(role,name)
 ff=[list(f.vertices)for f in ob.data.polygons];pairs.append((name,start,n,ob,ff))
body=next(x for x in pairs if 'integrated CC0' in x[0] or 'continuous organic remeshed' in x[0]);ward=[x for x in pairs if 'Wardrobe' in x[0] or 'scroll case' in x[0] or x[0].startswith('Vishakha •')];bsets=list(map(set,body[-1]))
def bn(n):return arm.data.bones[n]
def uv(a):return a.normalized()if a.length>1e-8 else Vector((1,0,0))
side='r';palm=bn(side+'-palm');long=uv(palm.tail_local-palm.head_local);across=uv(bn(side+'-finger-2-1').head_local-bn(side+'-finger-5-1').head_local);normal=uv(long.cross(across));
if normal.y>0:normal=-normal
axes={};letters=[]
for b in arm.data.bones:
 if not b.name.startswith(side+'-finger-'):continue
 digit=int(b.name.split('-')[2]);k=int(b.name.split('-')[3]);direction=uv(b.tail_local-b.head_local)
 target=uv(bn(side+'-finger-2-1').head_local-b.head_local) if digit==1 else normal
 axis=uv(direction.cross(target));local=b.matrix_local.to_3x3().inverted()@axis
 axes[b.name]=(uv(local),digit,k);letters.append(b.name)
for f in range(1,25):
 t=(f-1)/23;env=math.sin(math.pi*t)**2
 for name,(a,d,k) in axes.items():
  pb=arm.pose.bones[name];pb.rotation_mode='QUATERNION';angle=strength*env*(.62 if d==1 else 1.0)*(1.0 if k==1 else .90 if k==2 else .72)*(1+.05*(d-3));pb.rotation_quaternion=Quaternion(a,angle);pb.keyframe_insert('rotation_quaternion',frame=f,group=name)
log=[];frames=[];initial_lengths={b.name:(b.tail_local-b.head_local).length for b in arm.data.bones};maxerr=0.
for i in range(1,25):
 scene.frame_set(i);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();q=P.copy();bvh={}
 for name,start,n,obj,ff in pairs:
  ob=obj.evaluated_get(deps);vs=np.array([v.co for v in ob.data.vertices],dtype='f');q[start:start+n]=vs
  if name==body[0] or any(name==w[0]for w in ward):bvh[name]=BVHTree.FromPolygons(vs.tolist(),ff,all_triangles=False,epsilon=0)
 tree=bvh[body[0]];ss=len([(a,b)for a,b in tree.overlap(tree)if a<b and not bsets[a]&bsets[b]]);cc={w[0]:len(tree.overlap(bvh[w[0]]))for w in ward}
 lengths=max(abs((b.tail-b.head).length-initial_lengths[b.name])for b in arm.pose.bones);maxerr=max(maxerr,lengths)
 mx=float(np.max(np.linalg.norm(q-P,axis=1)));log.append({'frame':i,'body_self_nonadjacent':ss,'body_wardrobe_cross':cc,'max_displacement_m':mx,'max_bone_length_error_m':lengths});frames.append(q)
 print(role,i,'self',ss,'body wardrobe',sum(cc.values()),'length err',lengths,flush=True)
verdict='PASS' if all(x['body_self_nonadjacent']==0 and sum(x['body_wardrobe_cross'].values())==0 for x in log) and maxerr<1e-5 else 'RED'
scene.frame_set(1);arm.hide_set(True);bpy.context.view_layer.update();scene['motion_scope']='24 exact native fixed-length hand curl/release test; body collision measured every frame; other dynamics unverified.'
name='hand_motion_'+str(strength).replace('.','p');np.savez_compressed(o/(name+'_frames.npz'),p=np.asarray(frames,dtype='f'))
json.dump({'role':role,'base_geometry_sha':rec['geometrySHA'],'frame_count':24,'fps':24,'duration_s':1.0,'joint_count':len(axes),'scope':'Single hand smooth curl+release; exact native deform body/garment checked per frame. Not full dynamic or user approval.','max_bone_length_error_m':maxerr,'verdict':verdict,'frames':log},open(o/(name+'_QA.json'),'w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_'+name+'.blend')),compress=True);print('VERDICT',verdict,flush=True)
