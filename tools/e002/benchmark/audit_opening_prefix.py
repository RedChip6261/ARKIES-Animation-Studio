"""Full actual native 24fps excerpt geometry audit. No rendering if any scoped pair fails."""
import bpy,numpy as np,json,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent; s=bpy.context.scene
cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render)
shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'))
proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
hero=next(o for o in s.objects if o.name.endswith('animated geometry'))
body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'))
r=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Lakshmi'))
kr=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'))
center=np.array([-.030133853,-.20927236,1.052572012])
def mesh(o,dg):
 ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();p=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('co',p.ravel());mw=np.array(ev.matrix_world,dtype=float);v=p@mw[:3,:3].T+mw[:3,3];f=np.empty((len(me.loop_triangles),3),np.int32);me.loop_triangles.foreach_get('vertices',f.ravel());ev.to_mesh_clear()
 return v,f
def bvh(v,f):
 # Compact vertices on subsets and retain triangle indices.
 ids,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ids].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
def selfpairs(v,f,local=False):
 if local:f=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<.12]
 b=bvh(v,f);pairs=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2)
 pairs=pairs[pairs[:,0]<pairs[:,1]]
 a=f[pairs[:,0]];c=f[pairs[:,1]]
 return int(np.sum(~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))))
names={g.index:g.name for g in body.vertex_groups}
def ids(*tags,threshold=.3):return np.array([v.index for v in body.data.vertices if any(names[g.group].startswith(tags)and g.weight>threshold for g in v.groups)],dtype=np.int32)
hands={sd:ids(sd+'-hand',sd+'-finger-',threshold=.45)for sd in 'lr'}
torsoids=ids('pelvis','spine-','neck','head','l-thigh','r-thigh',threshold=.5)
# Expected actual geometry and fixed original armature are reused.
start=time.monotonic();rows=[]
for frame in range(1,88):
 s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 bv,bf=mesh(shirt,dg);pv,pf=mesh(cloth,dg);sv,sf=mesh(proxy,dg);hv,hf=mesh(hero,dg);v,f=mesh(body,dg)
 sb=bvh(sv,sf);kb=bvh(hv,hf);bb=bvh(bv,bf);pb=bvh(pv,pf);lb=pv[pf].mean(1);pairs=np.array(pb.overlap(bb),dtype=np.int32).reshape(-1,2)
 hfaces={sd:f[np.all(np.isin(f,hands[sd]),axis=1)]for sd in 'lr'}
 torso=f[np.all(np.isin(f,torsoids),axis=1)];tb=bvh(v,torso);hbs={sd:bvh(v,ff)for sd,ff in hfaces.items()}
 row={'frame':frame,'shirt_skin':len(bb.overlap(sb)),'pallu_skin':len(pb.overlap(sb)),'shirt_hero':len(bb.overlap(kb)),'pallu_hero':len(pb.overlap(kb)),'shirt_self_local':selfpairs(bv,bf,True),'pallu_self_local':selfpairs(pv,pf,True),'layer_local':int(np.sum(np.linalg.norm(lb[pairs[:,0]]-center,axis=1)<.12)),'layer_global':len(pairs),'actor':len(bvh(v,f).overlap(kb)),'elder_interhands':len(hbs['l'].overlap(hbs['r'])),'elder_hand_self':{sd:selfpairs(v,ff)for sd,ff in hfaces.items()},'elder_hand_torso':{sd:len(hbs[sd].overlap(tb))for sd in 'lr'},'head_gap_mm':1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length if 'neck' in r.pose.bones else 1000*(r.pose.bones['head'].head-r.pose.bones['neck-3'].tail).length}
 fail=any(row[k]for k in ['shirt_skin','pallu_skin','shirt_hero','pallu_hero','shirt_self_local','pallu_self_local','layer_local','actor','elder_interhands'])or any(row['elder_hand_self'].values())or any(row['elder_hand_torso'].values())or row['head_gap_mm']>0.01
 row['pass']=not fail;rows.append(row)
 if frame%8==0 or fail: print('AUDIT',frame,'pass',not fail,'local',row['shirt_skin'],row['pallu_skin'],row['shirt_self_local'],row['pallu_self_local'],row['layer_local'],'actor',row['actor'],'elapsed',round(time.monotonic()-start,1),flush=True)
 if frame%8==0 or fail:(P/'opening_prefix_geometry_partial.json').write_text(json.dumps(rows,indent=2))
(P/'opening_prefix_geometry.json').write_text(json.dumps(rows,indent=2))
print('RESULT',len(rows),sum(q['pass']for q in rows),'failed',[q['frame']for q in rows if not q['pass']], 'secs',round(time.monotonic()-start,1),flush=True)
