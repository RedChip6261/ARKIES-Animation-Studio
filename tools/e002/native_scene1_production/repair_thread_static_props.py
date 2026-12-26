"""Correct the latent static vessel collisions in the approved thread mechanics.
Keep exact native cloth/rig/hand/yarn actions untouched; original source preserved."""
import bpy,json,numpy as np,time,hashlib
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;s=bpy.context.scene
cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];milk=bpy.data.objects['Buttermilk inside cup'];lip=bpy.data.objects['Pitcher lip'];handle=bpy.data.objects['Pitcher handle'];stool=bpy.data.objects['Buttermilk work stool']
s.frame_set(25);bpy.context.view_layer.update()
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel());M=np.array(ev.matrix_world);v=v@M[:3,:3].T+M[:3,3]
 f=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',f.ravel());ev.to_mesh_clear();return v,f
def bvh(v,f):
 i,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[i].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
def overlaps(A,B):
 av,af=A;bv,bf=B;mn=av.min(0)-1e-7;mx=av.max(0)+1e-7;q=bv[bf];f=bf[(q.max(1)>=mn).all(1)&(q.min(1)<=mx).all(1)];return len(bvh(av,af).overlap(bvh(bv,f))) if len(f)else 0
def snap(o):
 v,f=mesh(o);return [v.min(0).tolist(),v.max(0).tolist()]
S=mesh(stool);top=float(S[0][:,2].max());old={'cup':snap(cup),'pot':snap(pot),'milk':snap(milk),'table':snap(stool)}
for o in (cup,pot,milk):
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True;o.animation_data_clear()
# same original tabletop; separated ceramics, physical base within 0.2mm of support.
cup.location=(.0675,-.61,top+.00020);pot.location=(.2675,-.61,top+.00020)
cup.rotation_mode='QUATERNION';cup.rotation_quaternion=(1,0,0,0);pot.rotation_mode='QUATERNION';pot.rotation_quaternion=(1,0,0,0)
milk.location=(0,0,.059-.074835);milk.rotation_mode='QUATERNION';milk.rotation_quaternion=(1,0,0,0);milk.scale=(.03706247/.04295447,.03706247/.04295447,1);milk.hide_render=False
bpy.context.view_layer.update()
C=mesh(cup);M=mesh(milk);D=mesh(pot);L=mesh(lip);H=mesh(handle)
# table clearances and true original inner clay profile.
inv=np.array(cup.matrix_world.inverted());ml=M[0]@inv[:3,:3].T+inv[:3,3]
CB=bvh(*C);cz=cup.matrix_world@Vector((0,0,float(ml[:,2].mean())));rr=[]
for j in range(32):
 a=2*np.pi*j/32;d=Vector((float(np.cos(a)),float(np.sin(a)),0));hit=CB.ray_cast(cz,d,.15)
 if hit[0]is not None:rr.append(hit[3])
static={'cup_stool':overlaps(C,S),'pot_stool':overlaps(D,S),'pot_cup':overlaps(D,C)+overlaps(L,C)+overlaps(H,C),'milk_cup':overlaps(M,C),'cup_bottom_gap_mm':float((C[0][:,2].min()-top)*1000),'pot_bottom_gap_mm':float((D[0][:,2].min()-top)*1000),'milk_local_z_mm':float(ml[:,2].mean()*1000),'milk_r_mm':float(np.linalg.norm(ml[:,:2],axis=1).max()*1000),'inner_min_mm':float(min(rr)*1000),'cup_bounds':snap(cup),'pot_bounds':snap(pot),'milk_bounds':snap(milk),'old_bounds':old}
print('STATIC_REAL',static,flush=True)
(P/'thread_repaired_static_props.json').write_text(json.dumps(static,indent=2))
static_ok=not any(static[k]for k in ['cup_stool','pot_stool','pot_cup','milk_cup'])and all(.05<static[k]<.5 for k in ['cup_bottom_gap_mm','pot_bottom_gap_mm'])and static['milk_r_mm']+0.1<static['inner_min_mm']
print('STATIC_GATE',static_ok,flush=True)
s['scope']='Exact original approved thread mechanics preserved. Corrected static vessels only: separated ceramic, real support, matching 59mm fill from actual pour. Placement transition still unapproved.'
s.frame_set(25);bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Thread_Prop_Continuity_Candidate.blend'),compress=True)
if not static_ok:raise RuntimeError('Static vessel geometry gate failed; preserve candidate as red only.')
targets=[o for o in s.objects if (o.name.startswith(('Lakshmi unique elderly female body','Lakshmi connected fitted blouse','Lakshmi continuous woven')) and not o.hide_render) or o.name.endswith('animated geometry') or 'aged brass bangle' in o.name]
proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));targets.append(proxy)
keep=set(targets+[cup,milk,pot,lip,handle,stool])
for o in list(keep):
 p=o.parent
 while p is not None:keep.add(p);p=p.parent
for o in s.objects:
 if o.type not in ('ARMATURE','EMPTY')and o not in keep:o.hide_viewport=True
bpy.context.view_layer.update()
rows=[];start=time.monotonic()
for f in range(25,121):
 s.frame_set(f);bpy.context.view_layer.update();props=[mesh(o)for o in [cup,pot,lip,handle,milk]]
 ov={}
 for o in targets:
  T=mesh(o);ov[o.name]=sum(overlaps(A,T)for A in props)
 row={'frame':f,'overlaps':ov,'pass':not any(ov.values())};rows.append(row)
 if f%8==0 or not row['pass']:print('THREAD_PROP_ACTOR',f,ov,'elapsed',round(time.monotonic()-start,2),flush=True)
 if f%8==0:(P/'thread_prop_actor_audit_partial.json').write_text(json.dumps(rows,indent=2))
(P/'thread_prop_actor_audit.json').write_text(json.dumps(rows,indent=2));print('THREAD_PROP_RESULT',sum(x['pass']for x in rows),len(rows),flush=True)
