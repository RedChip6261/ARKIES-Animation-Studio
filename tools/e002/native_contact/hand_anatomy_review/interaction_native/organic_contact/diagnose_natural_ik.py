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
print('OLD',audit(True),flush=True)
for sd in 'lr':
 S=r.pose.bones[sd+'-upper_arm'].head;E=r.pose.bones[sd+'-forearm'].head;W=r.pose.bones[sd+'-hand'].head;Y=(r.pose.bones[sd+'-hand'].tail-W).normalized();M,ang,NE=solve(sd,orig[sd+'-hand'],orig)
 print('OLD_AXIS',sd,list(S),list(E),list(W),'old angle',math.degrees((W-E).angle(Y)),'optimal',ang,'optimal elbow',list(NE),flush=True)
rows=[]
for l in [-45,-30,-15,0,15,30,45]:
 for rr in [-30,0,30]:
  restore(r,basis)
  M,la,le=solve('l',orig['l-hand'].copy(),orig,offset=l);N,ra,re=solve('r',orig['r-hand'].copy(),orig,offset=rr)
  if max(la,ra)>45:continue
  apply_absolute(r,{**M,**N});q=audit(False);row={'lo':l,'ro':rr,'wrist':[la,ra],'elbow_L':list(le),'elbow_R':list(re),**q};rows.append(row);print('SAMPLE',row,flush=True)
Path('diagnose_ik.json').write_text(json.dumps(rows,indent=2))
