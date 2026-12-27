"""Scoped native coordinated forward gesture diagnostic. Audit every actual
evaluated body and garment surface. Not full-body or prop interaction approval."""
import bpy,numpy as np,json,pathlib,sys,math
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;rec=json.load(open(o/'native.json'));P=np.load(o/'geometry.npz')['p'];QA=json.load(open(o/'native_blender_QA.json'))
bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_native.blend')));scene=bpy.context.scene;arm=next(x for x in scene.objects if x.type=='ARMATURE');arm.hide_set(False);scene.render.fps=24;scene.frame_start=1;scene.frame_end=48
pairs=[]
for s,r in zip(rec['sections'],QA['section_report']):
 name,start,n,*_=s;ob=bpy.data.objects[r['name']];p=np.array([v.co for v in ob.data.vertices],dtype='f');assert np.max(np.linalg.norm(p-P[start:start+n],axis=1))<1e-6
 ff=[list(f.vertices)for f in ob.data.polygons];pairs.append((name,start,n,ob,ff,list(map(set,ff))))
body=next(x for x in pairs if 'integrated CC0' in x[0]);ward=[x for x in pairs if 'Wardrobe' in x[0] or 'scroll case' in x[0] or x[0].startswith('Vishakha •')]
check=[body]+ward
def uv(a):return a.normalized()if a.length>1e-8 else Vector((1,0,0))
def aim(name,target):
 b=arm.data.bones[name];d=uv(b.tail_local-b.head_local);a=uv(d.cross(uv(Vector(target))));return uv(b.matrix_local.to_3x3().inverted()@a)
def ease(t):t=max(0,min(1,t));return 3*t*t-2*t*t*t
def pulse(t,on,up,hold,down):return ease((t-on)/up)*(1-ease((t-on-up-hold)/down))
# Intent is a restrained explanatory gesture: gaze leads, elbow bends, hand
# opens, release returns without constant-velocity mechanical interpolation.
pose=[('r-clavicle',aim('r-clavicle',(0,-.3,-.9)),.035,(.04,.32,.28,.30)),('r-upperarm',aim('r-upperarm',(-.16,-.82,-.53)),.28,(.08,.32,.22,.29)),('r-forearm',aim('r-forearm',(-.10,-.96,.14)),.54,(.13,.28,.21,.28)),('r-palm',aim('r-palm',(-.18,-.94,.10)),.09,(.20,.22,.18,.28))]
for f in range(1,49):
 t=(f-1)/47
 for name,a,amp,e in pose:
  PB=arm.pose.bones[name];PB.rotation_mode='QUATERNION';PB.rotation_quaternion=Quaternion(a,amp*pulse(t,*e));PB.keyframe_insert('rotation_quaternion',frame=f,group=name)
 # Note: native hand curl separately tested; no additional forced flex that
 # would obscure reach/cloth collision diagnosis.
log=[];frames=[];initial={b.name:(b.tail_local-b.head_local).length for b in arm.data.bones};maxerr=0.
for i in range(1,49):
 scene.frame_set(i);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();q=P.copy();bvh={};selfs={}
 for name,start,n,obj,ff,fsets in pairs:
  ob=obj.evaluated_get(deps);vs=np.array([v.co for v in ob.data.vertices],dtype='f');q[start:start+n]=vs
  if name in [x[0]for x in check]:
   tree=BVHTree.FromPolygons(vs.tolist(),ff,all_triangles=False,epsilon=0);bvh[name]=tree;selfs[name]=len([(a,b)for a,b in tree.overlap(tree)if a<b and not fsets[a]&fsets[b]])
 cross={}
 for k,one in enumerate(check):
  for two in check[k+1:]:cross[one[0]+' ↔ '+two[0]]=len(bvh[one[0]].overlap(bvh[two[0]]))
 lengths=max(abs((b.tail-b.head).length-initial[b.name])for b in arm.pose.bones);maxerr=max(maxerr,lengths)
 mx=float(np.max(np.linalg.norm(q-P,axis=1)));log.append({'frame':i,'self':selfs,'cross':cross,'max_displacement_m':mx,'max_bone_length_error_m':lengths});frames.append(q)
 print(role,i,'self',sum(selfs.values()),'cross',sum(cross.values()),'max',mx,flush=True)
verdict='PASS' if all(sum(x['self'].values())==sum(x['cross'].values())==0 for x in log)and maxerr<1e-5 else 'RED'
scene.frame_set(1);arm.hide_set(True);bpy.context.view_layer.update();scene['motion_scope']='48-frame native quiet explanatory reach diagnostic; see collision report; not scene approval.'
np.savez_compressed(o/'reach_diagnostic_frames.npz',p=np.asarray(frames,dtype='f'));json.dump({'role':role,'geometry_sha':rec['geometrySHA'],'frame_count':48,'fps':24,'max_bone_length_error_m':maxerr,'verdict':verdict,'frames':log,'scope':'Conservative four-joint upper limb gesture, full selected rest body/wardrobe intersection recount every frame; no contact or integrated episode approval.'},open(o/'reach_diagnostic_QA.json','w'),indent=2);bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_reach_diagnostic.blend')),compress=True);print('VERDICT',verdict,flush=True)
