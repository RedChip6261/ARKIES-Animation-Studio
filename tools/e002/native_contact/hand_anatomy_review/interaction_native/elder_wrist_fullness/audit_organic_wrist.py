"""Independent reloaded Blender source audit: actual changed skin, all scene contacts, bangles.
Run --all to check every native 24fps frame; no render or modification.
"""
import bpy, numpy as np,json,sys
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));bang=[o for o in s.objects if 'aged brass bangle' in o.name]
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
def bvh(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
names={g.index:g.name for g in body.vertex_groups};changed=set(json.loads(Path('refine_receipt.json').read_text())['changed_ids'])
vg=body.vertex_groups.get('Local wrist volume blend')
if vg:changed.update(v.index for v in body.data.vertices if any(g.group==vg.index and g.weight>1e-6 for g in v.groups))
def ids(tags,threshold):
 return [v.index for v in body.data.vertices if any(names[g.group].startswith(tags)and g.weight>threshold for g in v.groups)]
hand={sd:ids((sd+'-hand',sd+'-finger-'),.45)for sd in 'lr'}
handall={sd:ids((sd+'-hand',sd+'-forearm',sd+'-finger-'),.3)for sd in 'lr'}
tips={i:ids((f'l-finger-{i}-3',),.45)for i in [1,2]}
frames=range(1,145) if '--all' in sys.argv else [1,25,49,64,82,96,108,125,144];rows=[]
for fr in frames:
 s.frame_set(fr);bpy.context.view_layer.update();v,f=mesh(body);pv,pf=mesh(proxy);hv,hf=mesh(hero);B=bvh(v,f);P=bvh(pv,pf);H=bvh(hv,hf);C=bvh(*mesh(cloth));S=bvh(*mesh(shirt))
 Wf=f[np.any(np.isin(f,list(changed)),axis=1)];W=bvh(v,Wf);selfp=sum(not set(Wf[i])&set(f[j])for i,j in W.overlap(B))
 handself={};HB={}
 for sd in 'lr':
  h=f[np.all(np.isin(f,hand[sd]),axis=1)];b=bvh(v,h);handself[sd]=sum(i<j and not set(h[i])&set(h[j])for i,j in b.overlap(b));HB[sd]=bvh(v,f[np.any(np.isin(f,handall[sd]),axis=1)])
 rings={};RB=[]
 for o in bang:
  rv,rf=mesh(o);rb=bvh(rv,rf);RB.append(rb);rings[o.name]={'skin':len(rb.overlap(B)),'Krishna':len(rb.overlap(H)),'saree':len(rb.overlap(C)),'blouse':len(rb.overlap(S)),'nearest_skin_mm':float(min(B.find_nearest(p.tolist())[3]for p in rv)*1000)}
 tf=hf[np.all((hf>=27173)&(hf<=27228),axis=1)];TB=bvh(hv,tf);gaps={i:float(min(TB.find_nearest(v[k].tolist())[3]for k in ix)*1000)for i,ix in tips.items()}
 a={'frame':fr,'wrist_self_nonadjacent':selfp,'actor_skin':len(B.overlap(H)),'elder_hand_self':handself,'elder_interhands':len(HB['l'].overlap(HB['r'])),'skin_saree':len(P.overlap(C)),'skin_blouse':len(P.overlap(S)),'cloth_hero':len(C.overlap(H)),'blouse_hero':len(S.overlap(H)),'bangles':rings,'ring_ring':sum(len(RB[i].overlap(RB[j]))for i in range(len(RB))for j in range(i+1,len(RB))),'yarn_pad_gap_mm':gaps};rows.append(a);print(fr,'W',selfp,'A',a['actor_skin'],'H',handself,'I',a['elder_interhands'],'C',a['skin_saree'],a['skin_blouse'],'B',[(x['skin'],x['Krishna'],x['saree'],x['blouse'],round(x['nearest_skin_mm'],2))for x in rings.values()], 'RR',a['ring_ring'],flush=True)
Path('organic_all_frames_qa.json' if '--all' in sys.argv else 'organic_sample_frames_qa.json').write_text(json.dumps(rows,indent=2))
