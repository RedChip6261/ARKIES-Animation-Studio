import bpy,sys,json,time,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import mesh,bvh
s=bpy.context.scene
r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];h=next(o for o in s.objects if o.name.endswith('animated geometry'));e=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['S3 brass milk vessel'];lid=bpy.data.objects['S3 fitted trembling brass lid'];support=bpy.data.objects['S3 plastered support plinth'];center=np.array([-.030133853,-.20927236,1.052572012]);
frames=[1,41,43,89,130,131,220,272,273,315,317,380,423,424,470,516,517,560,620,621,651,688,689,750,808,809,850,886,887,925,964,965,1000,1060,1061,1130,1200]
def localself(v,f):
 f=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<.12]
 if not len(f):return 0
 b=bvh(v,f);p=np.array(b.overlap(b),dtype=int).reshape(-1,2);p=p[p[:,0]<p[:,1]];a=f[p[:,0]];c=f[p[:,1]];return int(np.sum(~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))))
rows=[];s.frame_set(1);bpy.context.view_layer.update();grip0=(kr.matrix_world@kr.pose.bones['FarHand'].matrix).inverted()@cup.matrix_world; efoot0={n:(r.matrix_world@r.pose.bones[n].head).copy()for n in ('l-foot','r-foot')}; milk=bpy.data.objects['Buttermilk inside cup'];names={g.index:g.name for g in h.vertex_groups};farids=[v.index for v in h.data.vertices if any(names[g.group].startswith(('FarHand','FarDigit'))and g.weight>.45 for g in v.groups)]
for frame in frames:
 s.frame_set(frame);bpy.context.view_layer.update();geo={o.name:mesh(o)for o in (h,e,proxy,shirt,cloth,cup,pot,lid,support)};bv={k:bvh(*v)for k,v in geo.items()};
 def ov(a,b):return len(bv[a.name].overlap(bv[b.name]))
 row={'frame':frame,'episode_s':(frame-1)/24+100,'camera':s.camera.name,'actor':ov(h,e),'pallu_skin':ov(cloth,proxy),'shirt_skin':ov(shirt,proxy),'pallu_hero':ov(cloth,h),'shirt_hero':ov(shirt,h),'cup_hero':ov(cup,h),'cup_elder':ov(cup,e),'pot_hero':ov(pot,h),'pot_elder':ov(pot,e),'pot_pallu':ov(pot,cloth),'lid_hero':ov(lid,h),'lid_elder':ov(lid,e),'support_hero':ov(support,h),'support_elder':ov(support,e),'support_cloth':ov(support,cloth),'shirt_self_local':localself(*geo[shirt.name]),'pallu_self_local':localself(*geo[cloth.name]),'head_gap_mm':(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length*1000}
 grip=(kr.matrix_world@kr.pose.bones['FarHand'].matrix).inverted()@cup.matrix_world;row['cup_grip_drift_mm']=1000*(grip.translation-grip0.translation).length;row['cup_grip_rotation_deg']=grip.to_quaternion().rotation_difference(grip0.to_quaternion()).angle*180/np.pi;row['nearest_cup_hand_mm']=1000*min((bv[cup.name].find_nearest(Vector(geo[h.name][0][i]))[3]for i in farids),default=10);row['elder_foot_drift_mm']=max(1000*(r.matrix_world@r.pose.bones[n].head-efoot0[n]).length for n in efoot0);mv,mf=mesh(milk);row['milk_level_z_span_mm']=float(np.ptp(mv[:,2])*1000)
 row['scoped_pass']=all(x==0 for k,x in row.items()if k not in ('frame','episode_s','camera','head_gap_mm','scoped_pass','cup_grip_drift_mm','cup_grip_rotation_deg','nearest_cup_hand_mm','elder_foot_drift_mm','milk_level_z_span_mm')) and row['head_gap_mm']<.01 and row['cup_grip_drift_mm']<.1 and row['cup_grip_rotation_deg']<.1 and row['elder_foot_drift_mm']<.1;rows.append(row);print('S3AUDIT',row,flush=True);(P/'scene3_geometry_samples.json').write_text(json.dumps(rows,indent=2))
print('PASS',sum(x['scoped_pass']for x in rows),'/',len(rows),flush=True)
