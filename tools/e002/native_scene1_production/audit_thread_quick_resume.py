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
targets=[o for o in s.objects if (o.name.startswith(('Lakshmi unique elderly female body','Lakshmi connected fitted blouse','Lakshmi continuous woven')) and not o.hide_render) or o.name.endswith('animated geometry') or 'aged brass bangle' in o.name]
proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));targets.append(proxy)
keep=set(targets+[cup,milk,pot,lip,handle,stool])
for o in list(keep):
 p=o.parent
 while p is not None:keep.add(p);p=p.parent
for o in s.objects:
 if o.type not in ('ARMATURE','EMPTY')and o not in keep:o.hide_viewport=True
bpy.context.view_layer.update()
rows=json.loads((P/'thread_prop_actor_audit_partial.json').read_text());start=time.monotonic()
fixed=[mesh(o) for o in [cup,pot,lip,handle,milk]]
fxtrees=[bvh(*A) for A in fixed];u_min=np.min([A[0].min(0)for A in fixed],axis=0)-1e-7;u_max=np.max([A[0].max(0)for A in fixed],axis=0)+1e-7
def check_target(T):
 v,f=T
 if (v.max(0)<u_min).any() or (v.min(0)>u_max).any():return 0
 q=v[f];range_faces=f[(q.max(1)>=u_min).all(1)&(q.min(1)<=u_max).all(1)]
 if len(range_faces)==0:return 0
 B=bvh(v,range_faces);return sum(len(A.overlap(B))for A in fxtrees)
props=[cup,pot,lip,handle,milk]
orig={o.name:np.array(o.matrix_world)for o in props}
for f in range(rows[-1]['frame']+1,121):
 s.frame_set(f);bpy.context.view_layer.update()
 assert all(np.max(np.abs(np.array(o.matrix_world)-orig[o.name]))<1e-7 for o in props)
 ov={o.name:check_target(mesh(o))for o in targets}
 row={'frame':f,'overlaps':ov,'pass':not any(ov.values())};rows.append(row)
 if f%8==0 or not row['pass']:print('THREAD_FAST_RESUME',f,ov,'elapsed',round(time.monotonic()-start,2),flush=True)
 if f%8==0:(P/'thread_prop_actor_audit_partial.json').write_text(json.dumps(rows,indent=2))
(P/'thread_prop_actor_audit.json').write_text(json.dumps(rows,indent=2));print('THREAD_PROP_RESULT',sum(x['pass']for x in rows),len(rows),flush=True)
