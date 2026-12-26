"""Retarget the actual supporting palm around its measured hero skin contact
rather than swinging the right elbow through the approved saree."""
import bpy,numpy as np,math,json,sys,random
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from elder_native_pose import capture,basis_capture,restore,arm_aim,apply_absolute
BASE=str(Path.cwd().parent/'organic_arm_rebuild/E002_Ammamma_Organic_Arm_Review_Candidate.blend')
NEW=str(Path.cwd()/'E002_Organic_Arm_Contact_Motion_Candidate.blend')
bpy.ops.wm.open_mainfile(filepath=BASE);s=bpy.context.scene;s.frame_set(64);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];prior=capture(r)
bpy.ops.wm.open_mainfile(filepath=NEW);s=bpy.context.scene;s.frame_set(64);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));orig=capture(r);basis=basis_capture(r);sd='r';B=r.data.bones
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
def BV(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
names={g.index:g.name for g in body.vertex_groups};ids=lambda tags,th:[v.index for v in body.data.vertices if sum(g.weight for g in v.groups if names[g.group].startswith(tags))>th]
v,f=mesh(body);kv,kf=mesh(hero);K=BV(kv,kf);L=BV(v,f[np.any(np.isin(f,ids(('l-hand','l-finger-'),.40)),axis=1)])
ri=ids(('r-hand','r-finger-'),.40);rf=f[np.any(np.isin(f,ri),axis=1)];ii,iv=np.unique(rf,return_inverse=True);ff=iv.reshape(-1,3);V=v[ii];imap={int(k):j for j,k in enumerate(ii)};pads=[imap[k]for k in ri if k in imap]
gap,k=min((K.find_nearest(V[k].tolist())[3],k)for k in pads);pivot=V[k];H0=orig['r-hand'];S=r.pose.bones['r-upper_arm'].head.copy();E0=prior['r-forearm'].translation.copy();W0=H0.translation;Y0=H0.to_quaternion()@Vector((0,1,0));F0=(W0-E0).normalized();seed=Y0.rotation_difference(F0);print('SUPPORT_PIVOT',list(pivot),gap*1000,'seedangle',math.degrees(seed.angle),flush=True)
def solve(H,limit=34,extra=0):
 W=H.translation.copy();D=W-S;dist=D.length;a=B['r-upper_arm'].length;c=B['r-forearm'].length
 if not abs(a-c)+.001<dist<a+c-.001:raise ValueError('reach')
 ax=D.normalized();along=(a*a-c*c+dist*dist)/(2*dist);C=S+along*ax;rad=math.sqrt(max(0,a*a-along*along));Y=H.to_quaternion()@Vector((0,1,0));pref=E0-C;pref-=pref.dot(ax)*ax;pref.normalize();opt=W-Y*c-C;opt-=opt.dot(ax)*ax
 if opt.length<1e-8:opt=pref
 opt.normalize();signed=math.atan2(ax.dot(pref.cross(opt)),pref.dot(opt))
 def get(x):
  E=C+(Quaternion(ax,signed*x+math.radians(extra))@pref)*rad;return E,math.degrees((W-E).angle(Y))
 E,ang=get(0)
 if ang>limit:
  E2,a2=get(1)
  if a2>limit:raise ValueError('angle')
  lo=0;hi=1
  for _ in range(12):
   m=(lo+hi)*.5;em,am=get(m)
   if am>limit:lo=m
   else:hi=m
  E,ang=get(hi)
 out={'r-upper_arm':arm_aim(orig['r-upper_arm'],S,E),'r-forearm':arm_aim(orig['r-forearm'],E,W),'r-hand':H}
 for fi in range(1,6):
  for j in range(1,4):
   n=f'r-finger-{fi}-{j}';pn=B[n].parent.name;out[n]=out[pn]@(orig[pn].inverted()@orig[n])
 return out,ang,E
rng=random.Random(73);best=[]
for it in range(2600):
 if it<1000 or not best or rng.random()<.18:
  q=Quaternion().slerp(seed,rng.uniform(0,.65));d=np.array([rng.uniform(-.17,.17)for _ in range(3)]);q=Quaternion(Vector(d),np.linalg.norm(d))@q if np.linalg.norm(d)>1e-7 else q
  tr=np.array([rng.uniform(-.006,.006)for _ in range(3)])
 else:
  c=rng.choice(best[:min(40,len(best))]);q0=Quaternion(c['q']);sig=.85 if it<1700 else .42;d=np.array([rng.gauss(0,.055*sig)for _ in range(3)]);q=Quaternion(Vector(d),np.linalg.norm(d))@q0 if np.linalg.norm(d)>1e-8 else q0;tr=np.array(c['tr'])+np.array([rng.gauss(0,.0014*sig)for _ in range(3)]);tr=np.clip(tr,-.012,.012)
 q.normalize();T=Matrix.Translation(Vector(pivot+tr))@q.to_matrix().to_4x4()@Matrix.Translation(-Vector(pivot));H=T@H0
 try:_,wa,E=solve(H)
 except ValueError:continue
 ed=(E-E0).length*1000
 if ed>30:continue
 V2=(V-pivot)@np.asarray(q.to_matrix()).T+pivot+tr;gap=1000*min(K.find_nearest(V2[k].tolist())[3]for k in pads)
 if gap>2.0:continue
 b=BVHTree.FromPolygons(V2.tolist(),ff.tolist(),all_triangles=True)
 if b.overlap(K)or b.overlap(L):continue
 score=.075*ed+abs(gap-.5)+.03*max(0,wa-28)
 row={'q':list(q),'tr':tr.tolist(),'gap':gap,'wa':wa,'elbow_delta_mm':ed,'score':score,'Hr':[list(x)for x in H]};best.append(row);best.sort(key=lambda x:x['score']);best=best[:60]
 if it%500==0:print('SUPPORT_SEARCH',it,best[0],flush=True)
Path('support_rigid_rank.json').write_text(json.dumps(best,indent=2));print('BEST',best[:4],flush=True)
for j,c in enumerate(best[:24]):
 restore(r,basis);H=Matrix(c['Hr'])
 try:M,ang,E=solve(H,limit=34);apply_absolute(r,M)
 except ValueError:continue
 v,f=mesh(body);A=BV(v,f);P=BV(*mesh(proxy));C=BV(*mesh(cloth));Sh=BV(*mesh(shirt));hh=BV(v,f[np.any(np.isin(f,ids(('r-forearm','r-hand','r-finger-'),.35)),axis=1)]);l=BV(v,f[np.any(np.isin(f,ids(('l-forearm','l-hand','l-finger-'),.35)),axis=1)])
 a={'actor':len(A.overlap(K)),'interhands':len(hh.overlap(l)),'skin_saree':len(P.overlap(C)),'skin_blouse':len(P.overlap(Sh)),'gap':1000*min(K.find_nearest(v[k].tolist())[3]for k in ri)}
 print('ACTUAL_SUP',j,ang,a,flush=True)
 if a['actor']==0 and a['interhands']==0 and a['skin_saree']==0 and a['skin_blouse']==0 and a['gap']<2:
  row={**c,**a,'reference_frame':64,'wrist':ang,'old_Hr':[list(z)for z in H0]};Path('support_pose_candidate.json').write_text(json.dumps(row,indent=2));print('SUPPORT_PASS',row,flush=True);break
