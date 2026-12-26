import bpy,numpy as np,math,json,sys,time
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent))
from elder_native_pose import capture,basis_capture,restore,arm_target,apply_absolute
src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));body=bpy.data.objects['Lakshmi unique elderly female body'];cloth=bpy.data.objects['Seated coherent continuous garment control surface'];shirt=bpy.data.objects['Lakshmi connected fitted blouse']
F=Vector((-.858,-.514,0)).normalized();U=Vector((0,0,1));L=U.cross(F)
sv,sf,*_=evaluated(skin);sb=bvh(sv,sf)
v,f,*_=evaluated(cloth,-1);lf=f[np.all(f<157*41,axis=1)];lt=bvh(v,lf);ct=bvh(v,f)
G={g.index:g.name for g in skin.vertex_groups};owner=[];hands=[]
for x in skin.data.vertices:
 a=[sum(w.weight for w in x.groups if G[w.group].startswith(sd+'-')and any(t in G[w.group]for t in ('upper_arm','forearm','hand','finger')))for sd in 'lr']
 b=[sum(w.weight for w in x.groups if G[w.group].startswith(sd+'-')and any(t in G[w.group]for t in ('hand','finger')))for sd in 'lr']
 owner.append('lr'[0 if a[0]>a[1]else 1]if max(a)>.2 else '')
 hands.append('lr'[0 if b[0]>b[1]else 1]if max(b)>.5 else '')
owner=np.array(owner);hands=np.array(hands)
def detail(v,f):
 b=bvh(v,f);pairs=np.array(b.overlap(b),dtype=int).reshape(-1,2);pairs=pairs[pairs[:,0]<pairs[:,1]];x=f[pairs[:,0]];y=f[pairs[:,1]];pairs=pairs[~np.any(x[:,:,None]==y[:,None,:],axis=(1,2))]
 row=np.mean(f//41,axis=1);bins=np.floor(row[pairs]/20).astype(int);d={}
 for i,j in bins:d[f'{min(i,j)*20}:{max(i,j)*20}']=d.get(f'{min(i,j)*20}:{max(i,j)*20}',0)+1
 pp=np.array(b.overlap(sb),dtype=int).reshape(-1,2);d2={}
 for i,j in pp:
  label=owner[sf[j][0]]or 'torso/lower';d2[label]=d2.get(label,0)+1
 return {'self':len(pairs),'regions':d,'skin':len(pp),'owner':d2}
print('NEW LOWER',detail(v,lf),flush=True);print('NEW FULL',detail(v,f),flush=True)
# Use actual subdivided continuous cloth for native IK contact tests.
cv,cf,*_=evaluated(cloth,0)
# Capture actual stable row attribute on evaluated mesh for exact lower subset.
dg=bpy.context.evaluated_depsgraph_get();ev=cloth.evaluated_get(dg);me=ev.to_mesh();at=me.attributes['source continuous row'];rr=np.empty(len(me.vertices),np.float32);at.data.foreach_get('value',rr);ev.to_mesh_clear()
cf0=cf[np.all(rr[cf]<156.99,axis=1)];ct=bvh(cv,cf);lt=bvh(cv,cf0)
# Preserve exact rigid pose other than chosen two arm chains.
oldaction=r.animation_data.action;oldaction.use_fake_user=True;pose=basis_capture(r);r.animation_data.action=None;restore(r,pose)
vis={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o not in [r,skin]:o.hide_viewport=True
skin.hide_viewport=False;r.hide_viewport=False;bpy.context.view_layer.update()
def actual_skin():
 dg=bpy.context.evaluated_depsgraph_get();e=skin.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();p=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',p.ravel());mw=np.array(e.matrix_world,dtype=float);v=p@mw[:3,:3].T+mw[:3,3];f=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',f.ravel());e.to_mesh_clear();return v,f
def score_pose(sd):
 vv,ff=actual_skin();fs=ff[np.any(owner[ff]==sd,axis=1)];b=bvh(vv,fs);lo=len(b.overlap(lt));allp=len(b.overlap(ct));hv=vv[hands==sd];d=np.array([lt.find_nearest(Vector(q))[3]for q in hv]);nearest=float(d.min());mean=float(np.quantile(d,.2));return lo,allp,nearest,mean
results={}
for sd in 'lr':
 orig=capture(r);basis=basis_capture(r);H0=orig[sd+'-hand'];W0=H0.translation.copy();oldY=H0.to_quaternion()@Vector((0,1,0))
 # Use actual old hand shape and contact location, with reachable fixed-bone IK.
 hip=r.pose.bones[sd+'-thigh'].head;kn=r.pose.bones[sd+'-thigh'].tail
 print('REST',sd,'wrist',list(W0),'thigh',list(hip),list(kn),'oldY',list(oldY),'base',score_pose(sd),flush=True)
 best=None;trials=0;begin=time.monotonic()
 # Broad purposeful but bounded search: lift/outward/forward hand; choose natural palm direction and elbow swivel.
 for dz in [-.065,-.045,-.025,-.010,0,.018,.036]:
  for dx in [0,.024,.045,-.025]:
   for dy in [-.04,-.02,0,.020,.042]:
    for sw in [-24,0,24]:
     off=U*dz+F*dx+(L if sd=='l'else -L)*dy;W=W0+off
     restore(r,basis);H=H0.copy();H.translation=W
     try:
      M=arm_target(r,sd,orig,H,sw);E=M[sd+'-forearm'].translation;Y=(W-E).normalized();desired=(Y*.76+oldY*.24).normalized();H=(oldY.rotation_difference(desired)@H0.to_quaternion()).to_matrix().to_4x4();H.translation=W;M=arm_target(r,sd,orig,H,sw);apply_absolute(r,M)
     except ValueError:continue
     lo,allp,near,mean=score_pose(sd);trials+=1;cost=(lo,abs(near-.003)*1000+abs(mean-.010)*300+allp*.025+off.length*60+abs(sw)*.03)
     if best is None or cost<best[0]:
      best=(cost,lo,allp,near,mean,off.copy(),sw,basis_capture(r));print('BEST',sd,best[:7],flush=True)
    if best and best[1]==0 and best[3]<.006 and best[4]<.018:break
   if best and best[1]==0 and best[3]<.006 and best[4]<.018:break
  if best and best[1]==0 and best[3]<.006 and best[4]<.018:break
 assert best;restore(r,best[-1]);results[sd]={'lower_pairs':best[1],'all_pairs':best[2],'nearest_mm':best[3]*1000,'p20_mm':best[4]*1000,'offset':list(best[5]),'swivel':best[6],'trials':trials,'seconds':round(time.monotonic()-begin,1)};print('REST RESULT',sd,results[sd],flush=True)
for o in s.objects:o.hide_viewport=vis[o.name]
cloth.hide_viewport=False;skin.hide_viewport=False;skin.hide_render=True;body.hide_viewport=False
r.animation_data.action=bpy.data.actions.new('Coherent seated rest contact native pose')
for b in r.pose.bones:
 for k in ('location','rotation_quaternion','scale'):b.keyframe_insert(k,frame=32,group=b.name)
bpy.context.view_layer.update();s.frame_set(32)
(P/'seated_rest_contact_search_v2.json').write_text(json.dumps(results,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(P/'Seated_Coherent_Rest_Arm_V2_Review.blend'))
