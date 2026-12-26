import bpy,math,json,numpy as np,sys
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from elder_native_pose import capture,basis_capture,restore,arm_aim,apply_absolute,lean,pelvis_sink,spin_world
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];kr=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'));body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));bang=[o for o in s.objects if 'aged brass bangle' in o.name]
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
def BV(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
names={g.index:g.name for g in body.vertex_groups};ids=lambda tags,th: [v.index for v in body.data.vertices if sum(g.weight for g in v.groups if names[g.group].startswith(tags))>th]
hands={sd:ids((sd+'-forearm',sd+'-hand',sd+'-finger-'),.35)for sd in 'lr'};tips={k:ids((f'l-finger-{k}-3',),.45)for k in (1,2)}
def solve(sd,H,orig,shoulder=None,offset=0):
 B=r.data.bones;P=r.pose.bones;S=shoulder if shoulder is not None else P[sd+'-upper_arm'].head.copy();W=H.translation.copy();a=B[sd+'-upper_arm'].length;c=B[sd+'-forearm'].length;D=W-S;dist=D.length
 if dist>=a+c-.001 or dist<=abs(a-c)+.001:raise ValueError(f'reach {dist}')
 ax=D.normalized();along=(a*a-c*c+dist*dist)/(2*dist);C=S+along*ax;rad=math.sqrt(max(0,a*a-along*along));Y=H.to_quaternion()@Vector((0,1,0));pole=W-Y*c-C;pole-=pole.dot(ax)*ax
 if pole.length<1e-8:pole=orig[sd+'-forearm'].translation-C;pole-=pole.dot(ax)*ax
 pole.normalize();E=C+(Quaternion(ax,math.radians(offset))@pole)*rad
 out={sd+'-upper_arm':arm_aim(orig[sd+'-upper_arm'],S,E),sd+'-forearm':arm_aim(orig[sd+'-forearm'],E,W),sd+'-hand':H}
 for fi in range(1,6):
  for j in range(1,4):
   n=f'{sd}-finger-{fi}-{j}';pn=B[n].parent.name;out[n]=out[pn]@(orig[pn].inverted()@orig[n])
 return out,math.degrees((W-E).angle(Y)),E
s.frame_set(82);bpy.context.view_layer.update();orig=capture(r);basis=basis_capture(r);kv,kf=mesh(hero);KB=BV(kv,kf);TB=BV(kv,kf[np.all((kf>=27173)&(kf<=27228),axis=1)])
def audit(heavy=False):
 v,f=mesh(body);A=BV(v,f);h={sd:BV(v,f[np.any(np.isin(f,hands[sd]),axis=1)])for sd in 'lr'};out={'actor':len(A.overlap(KB)),'handL':len(h['l'].overlap(KB)),'handR':len(h['r'].overlap(KB)),'inter':len(h['l'].overlap(h['r'])),'tipgaps':[1000*min(TB.find_nearest(v[k].tolist())[3]for k in tips[i])for i in (1,2)]}
 if heavy:
  PB=BV(*mesh(proxy));C=BV(*mesh(cloth));S=BV(*mesh(shirt));out['cloth']=[len(PB.overlap(C)),len(PB.overlap(S))];out['rings']=[len(BV(*mesh(o)).overlap(A))for o in bang]
 return out


import random
rng=random.Random(411)
v,f=mesh(body);own=ids(('l-hand','l-finger-'),.35);hf=f[np.any(np.isin(f,own),axis=1)];ii,iv=np.unique(hf,return_inverse=True);ff=iv.reshape(-1,3);VV=v[ii];imap={int(i):j for j,i in enumerate(ii)};tiplocal={i:[imap[k]for k in tips[i]if k in imap]for i in (1,2)}
tippt=[]
for i in (1,2):
 gap,k=min((TB.find_nearest(VV[k].tolist())[3],k)for k in tiplocal[i]);tippt.append(VV[k])
pivot=(tippt[0]+tippt[1])*.5;ydir=Vector(kv[27221:27229].mean(0)-kv[27173:27181].mean(0)).normalized();S0=r.pose.bones['l-upper_arm'].head.copy();E0=r.pose.bones['l-forearm'].head.copy();W0=r.pose.bones['l-hand'].head.copy();Y0=orig['l-hand'].to_quaternion()@Vector((0,1,0));F0=(W0-E0).normalized();seed=Y0.rotation_difference(F0);print('YARN',list(ydir),'correct angle',math.degrees(seed.angle),flush=True)
def closest(sd,H,orig,limit=33.,shoulder=None,extra=0.):
 B=r.data.bones;P=r.pose.bones;S=shoulder if shoulder is not None else P[sd+'-upper_arm'].head.copy();W=H.translation.copy();a=B[sd+'-upper_arm'].length;c=B[sd+'-forearm'].length;D=W-S;dist=D.length
 if not abs(a-c)+.001<dist<a+c-.001:raise ValueError('reach')
 ax=D.normalized();along=(a*a-c*c+dist*dist)/(2*dist);C=S+along*ax;rad=math.sqrt(max(0,a*a-along*along));Y=H.to_quaternion()@Vector((0,1,0));pref=orig[sd+'-forearm'].translation-C;pref-=pref.dot(ax)*ax;pref.normalize();opt=W-Y*c-C;opt-=opt.dot(ax)*ax
 if opt.length<1e-8:opt=pref
 opt.normalize();signed=math.atan2(ax.dot(pref.cross(opt)),pref.dot(opt))
 def get(x):
  E=C+(Quaternion(ax,signed*x+math.radians(extra))@pref)*rad;return E,math.degrees((W-E).angle(Y))
 E,ang=get(0)
 if ang>limit:
  E2,a2=get(1)
  if a2>limit:raise ValueError('wrist')
  lo=0;hi=1
  for _ in range(12):
   m=(lo+hi)*.5;em,am=get(m)
   if am>limit:lo=m
   else:hi=m
  E,ang=get(hi)
 out={sd+'-upper_arm':arm_aim(orig[sd+'-upper_arm'],S,E),sd+'-forearm':arm_aim(orig[sd+'-forearm'],E,W),sd+'-hand':H}
 for fi in range(1,6):
  for j in range(1,4):
   n=f'{sd}-finger-{fi}-{j}';pn=B[n].parent.name;out[n]=out[pn]@(orig[pn].inverted()@orig[n])
 return out,ang,E
best=[]
for it in range(5200):
 if it<1600 or not best or rng.random()<.16:
  a=rng.uniform(0,.70);q0=Quaternion().slerp(seed,a)
  # Thread-aligned roll plus modest additional wrist orientation exploration
  q=Quaternion(ydir,math.radians(rng.uniform(-45,45)))@q0
  d=np.array([rng.uniform(-.22,.22)for _ in range(3)]);q=Quaternion(Vector(d),np.linalg.norm(d))@q if np.linalg.norm(d)>1e-7 else q
  tr=np.array([rng.uniform(-.007,.007),rng.uniform(-.007,.007),rng.uniform(-.007,.007)])
 else:
  c=rng.choice(best[:min(50,len(best))]);q0=Quaternion(c['q']);w=.7 if it<3200 else .38;d=np.array([rng.gauss(0,.08*w)for _ in range(3)]);q=Quaternion(Vector(d),np.linalg.norm(d))@q0 if np.linalg.norm(d)>1e-8 else q0
  tr=np.array(c['tr'])+np.array([rng.gauss(0,.0016*w)for _ in range(3)]);tr=np.clip(tr,-.018,.018)
 q.normalize();T=Matrix.Translation(Vector(pivot+tr))@q.to_matrix().to_4x4()@Matrix.Translation(-Vector(pivot));H=T@orig['l-hand']
 try:_,wa,E=closest('l',H,orig,limit=34.)
 except ValueError:continue
 ed=(E-E0).length*1000
 # Avoid mechanically crossing her upper torso. Actual garment check is below.
 if ed>72:continue
 X=(VV-pivot)@np.asarray(q.to_matrix()).T+pivot+tr
 gaps=[1000*min(TB.find_nearest(X[k].tolist())[3]for k in tiplocal[i])for i in (1,2)]
 if max(gaps)>2.8:continue
 cross=len(BVHTree.FromPolygons(X.tolist(),ff.tolist(),all_triangles=True).overlap(KB))
 if cross>0:continue
 score=sum(abs(g-.45)for g in gaps)+.075*ed+.05*max(0,wa-27)
 row={'q':list(q),'tr':tr.tolist(),'gaps':gaps,'elbow_delta_mm':ed,'wa':wa,'score':score,'Hl':[list(z)for z in H]}
 best.append(row);best.sort(key=lambda x:x['score']);best=best[:100]
 if it%500==0:print('BROAD',it,best[0],flush=True)
Path('natural_rigid_rank.json').write_text(json.dumps(best,indent=2));print('BROAD_BEST',best[:4],flush=True)
rows=[]
# Actual native scene, skin and clothing. Try exact previous shoulder posture
# first, then small full-body torso turn and lean to avoid garments naturally.
for j,c in enumerate(best[:35]):
 H=Matrix(c['Hl']);Hr=orig['r-hand'].copy()
 for turn,tilt,limit in [(0,0,34),(0,0,38),(-5,0,34),(5,0,34),(0,-3,34),(0,3,34)]:
  restore(r,basis)
  if turn:spin_world(r,'spine-3',Vector((0,0,1)),math.radians(turn))
  if tilt:lean(r,tilt)
  try:M,la,le=closest('l',H,orig,limit=limit);N,ra,re=closest('r',Hr,orig,limit=36.)
  except ValueError:continue
  apply_absolute(r,{**M,**N});a=audit(True);row={'index':j,'turn':turn,'tilt':tilt,'limit':limit,'wrist':[la,ra],'Hl':c['Hl'],'Hr':[list(x)for x in Hr],'q':c['q'],'tr':c['tr'],'pivot':pivot.tolist(),'elbow_delta_mm':(le-E0).length*1000,**a};rows.append(row);print('NATURAL_ACTUAL',row,flush=True)
  if a['actor']==0 and a['inter']==0 and max(a['tipgaps'])<1.8 and max(a['cloth'])==0:
   row['all_bones']={n:[list(x)for x in m]for n,m in capture(r).items()};Path('held_pose_candidate.json').write_text(json.dumps(row,indent=2));print('PASS',row,flush=True);break
 if Path('held_pose_candidate.json').exists():break
Path('natural_actual_rank.json').write_text(json.dumps(rows,indent=2))
