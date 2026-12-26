import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from perform_two_actors import NativeInteraction
s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Lakshmi'));kr=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'));body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'))
def mesh(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();v=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',v);mat=np.array(ev.matrix_world,dtype=float);v=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3];f=np.empty(len(me.loop_triangles)*3,dtype=np.int32);me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3);ev.to_mesh_clear();return v,f
def bvh(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
names={g.index:g.name for g in body.vertex_groups};
def ids(*tags,threshold=.3):return [v.index for v in body.data.vertices if any(names[g.group].startswith(tags)and g.weight>threshold for g in v.groups)]
handids={sd:ids(sd+'-hand',sd+'-finger-',sd+'-forearm')for sd in 'lr'};handonly={sd:ids(sd+'-hand',sd+'-finger-',threshold=.45)for sd in 'lr'};tipids={str(fi):ids(f'l-finger-{fi}-3',threshold=.45)for fi in (1,2)};rightpad=ids('r-hand','r-finger-',threshold=.45)
def audit():
 v,f=mesh(body);kv,kf=mesh(hero);kb=bvh(kv,kf);hb={sd:bvh(v,f[np.any(np.isin(f,handids[sd]),axis=1)])for sd in 'lr'};cb=bvh(*mesh(cloth));sb=bvh(*mesh(shirt));pb=bvh(*mesh(proxy));tips={};tf=kf[np.all((kf>=27173)&(kf<=27228),axis=1)];tb=bvh(kv,tf);selfp={}
 for sd in 'lr':
  sf=f[np.all(np.isin(f,handonly[sd]),axis=1)];b=bvh(v,sf);selfp[sd]=sum(a<b0 and not bool(set(sf[a])&set(sf[b0]))for a,b0 in b.overlap(b))
 for fi,ii in tipids.items():
  gap,k=min((tb.find_nearest(v[k].tolist())[3],k)for k in ii);tips[fi]={'gap_mm':float(gap*1000),'point':v[k].tolist()}
 result={'actor_l':len(hb['l'].overlap(kb)),'actor_r':len(hb['r'].overlap(kb)),'elder_interhands':len(hb['l'].overlap(hb['r'])),'full_actor':len(bvh(v,f).overlap(kb)),'elder_self':selfp,'skin_saree':len(cb.overlap(pb)),'skin_blouse':len(sb.overlap(pb)),'saree_vs_krishna':len(cb.overlap(kb)),'blouse_vs_krishna':len(sb.overlap(kb)),'saree_blouse':len(cb.overlap(sb)),'tail_pad_gaps':tips,'support_gap_mm':1000*min(kb.find_nearest(v[k].tolist())[3]for k in rightpad),'actual_yarn_tip':kv[27221:27229].mean(0).tolist(),'feet':{sd:list(r.pose.bones[sd+'-foot'].head)for sd in 'lr'},'krishna_head':list(kr.pose.bones['Head'].head),'krishna_wrist':list(kr.pose.bones['FarHand'].head)}
 # Original procedural Krishna finger components separate; verify actual
 # unique-finger intersections, not intentional attached skin/clothing seams.
 out={}
 for sd,starts in [('Near',[24855,24985,25115,25245,25375]),('Far',[29053,29183,29313,29443,29573])]:
  fs=[kf[np.all((kf>=j)&(kf<j+130),axis=1)]for j in starts];bs=[bvh(kv,q)for q in fs];out[sd]=sum(len(bs[i].overlap(bs[j]))for i in range(5)for j in range(i+1,5))
 result['krishna_interdigits']=out
 distal={}
 for sd,starts in [('Near',[24855,24985,25115,25245,25375]),('Far',[29053,29183,29313,29443,29573])]:
  fs=[kf[np.all((kf>=j+30)&(kf<j+130),axis=1)]for j in starts];bs=[bvh(kv,q)for q in fs];distal[sd]=sum(len(bs[i].overlap(bs[j]))for i in range(5)for j in range(i+1,5))
 result['krishna_distal_interdigits']=distal
 # Additional actual face strip v. retained skin, excluding adjacent faces
 # only by exact shared vertex; report inherited thenar root separately.
 q=np.all(((kf>=25505)&(kf<=25582))|((kf>=28817)&(kf<=28838)),axis=1)&np.any(kf<25557,axis=1);bf=kf[q];allskin=kf[np.all(((kf>=25505)&(kf<=26674))|((kf>=28597)&(kf<=29702)),axis=1)];B=bvh(kv,bf);S=bvh(kv,allskin);bad=[(i,j)for i,j in B.overlap(S) if not set(bf[i])&set(allskin[j])];result['bridge_skin_nonadjacent_pairs']=len(bad);result['bridge_nonroot_pairs']=sum(not np.all((allskin[j]>=28927)&(allskin[j]<=29052))for i,j in bad);return result

rows=[]
for f in range(1,145):
 s.frame_set(f);bpy.context.view_layer.update();a=audit();rows.append({'frame':f,**a});print('REPLAY',f,a['full_actor'],a['elder_self'],a['skin_saree'],a['skin_blouse'],a['saree_vs_krishna'],a['blouse_vs_krishna'],a['bridge_nonroot_pairs'],a['bridge_skin_nonadjacent_pairs'],flush=True)
Path('wrist_recovery/wrist_recovery_independent_all_frames.json').write_text(json.dumps(rows,indent=2))
