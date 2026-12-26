"""Independent actual evaluated native motion audit including full arm and bands.
No source edits. Sample gate before all-frame gate."""
import bpy,numpy as np,json,sys,math
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));bang=[o for o in s.objects if 'aged brass bangle' in o.name]
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
def bvh(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
names={g.index:g.name for g in body.vertex_groups};ids=lambda t,x:[v.index for v in body.data.vertices if sum(g.weight for g in v.groups if names[g.group].startswith(t))>x]
hand={sd:ids((sd+'-hand',sd+'-finger-'),.45)for sd in 'lr'};arm={sd:ids((sd+'-upper_arm',sd+'-forearm',sd+'-hand',sd+'-finger-'),.50)for sd in 'lr'};fullhand={sd:ids((sd+'-forearm',sd+'-hand',sd+'-finger-'),.35)for sd in 'lr'};tipids={i:ids((f'l-finger-{i}-3',),.45)for i in [1,2]}
frames=range(90,98) if '--release' in sys.argv else [*range(1,25),*range(121,145)] if '--outside' in sys.argv else range(25,121) if '--window' in sys.argv else range(1,145) if '--all' in sys.argv else [1,12,24,36,48,55,60,64,72,82,90,96,108,120,132,144];rows=[]
for f0 in frames:
 s.frame_set(f0);bpy.context.view_layer.update();v,f=mesh(body);pv,pf=mesh(proxy);kv,kf=mesh(hero);B=bvh(v,f);P=bvh(pv,pf);K=bvh(kv,kf);C=bvh(*mesh(cloth));S=bvh(*mesh(shirt));rbs=[]
 selfp={};arms={};HB={};arm_bvh={};ep={}
 for sd in 'lr':
  sf=f[np.all(np.isin(f,hand[sd]),axis=1)];b=bvh(v,sf);selfp[sd]=sum(i<j and not set(sf[i])&set(sf[j])for i,j in b.overlap(b))
  af=f[np.all(np.isin(f,arm[sd]),axis=1)];a=bvh(v,af);arm_bvh[sd]=a;arms[sd]=sum(i<j and not set(af[i])&set(af[j])for i,j in a.overlap(a));HB[sd]=bvh(v,f[np.any(np.isin(f,fullhand[sd]),axis=1)])
  p=r.pose.bones;w=p[sd+'-hand'].head;el=p[sd+'-forearm'].head;mid=p[sd+'-finger-3-1'].head;ep[sd]={'wrist_deg':math.degrees((w-el).angle(mid-w)),'upper_length_error_mm':abs(p[sd+'-upper_arm'].length-r.data.bones[sd+'-upper_arm'].length)*1000,'forearm_length_error_mm':abs(p[sd+'-forearm'].length-r.data.bones[sd+'-forearm'].length)*1000}
 rings={}
 for o in bang:
  rv,rf=mesh(o);rb=bvh(rv,rf);rbs.append(rb);rings[o.name]={'skin':len(rb.overlap(B)),'hero':len(rb.overlap(K)),'cloth':len(rb.overlap(C)),'blouse':len(rb.overlap(S)),'gap_mm':float(min(B.find_nearest(q.tolist())[3]for q in rv)*1000)}
 tf=kf[np.all((kf>=27173)&(kf<=27228),axis=1)];T=bvh(kv,tf);gaps={i:1000*min(T.find_nearest(v[k].tolist())[3]for k in ix)for i,ix in tipids.items()}
 q={'frame':f0,'actor':len(B.overlap(K)),'actor_hands':{sd:len(HB[sd].overlap(K))for sd in 'lr'},'interhands':len(HB['l'].overlap(HB['r'])),'hand_self':selfp,'arm_self':arms,'skin_saree':len(P.overlap(C)),'skin_blouse':len(P.overlap(S)),'saree_hero':len(C.overlap(K)),'blouse_hero':len(S.overlap(K)),'arm_saree':{sd:len(arm_bvh[sd].overlap(C))for sd in 'lr'},'arm_blouse':{sd:len(arm_bvh[sd].overlap(S))for sd in 'lr'},'rings':rings,'ring_ring':sum(len(rbs[i].overlap(rbs[j]))for i in range(len(rbs))for j in range(i+1,len(rbs))),'yarn_pad_gap_mm':gaps,'support_gap_mm':1000*min(K.find_nearest(v[k].tolist())[3]for k in hand['r']),'kinematics':ep,'feet':{sd:list(r.pose.bones[sd+'-foot'].head)for sd in 'lr'}};rows.append(q);print('QA',f0,'A',q['actor'],q['actor_hands'],'I',q['interhands'],'H',selfp,'AR',arms,'C',q['skin_saree'],q['skin_blouse'],q['arm_saree'],q['arm_blouse'],'R',[(k[0],o['skin'],o['hero'],o['cloth'])for k,o in rings.items()], 'GAPS',list(gaps.values()),'SUP',q['support_gap_mm'],'W',[round(x['wrist_deg'],1)for x in ep.values()],flush=True)
Path('organic_contact_release_qa.json' if '--release' in sys.argv else 'organic_contact_outside_qa.json' if '--outside' in sys.argv else 'organic_contact_window_qa.json' if '--window' in sys.argv else 'organic_contact_all_qa.json' if '--all' in sys.argv else 'organic_contact_sample_qa.json').write_text(json.dumps(rows,indent=2))
