import bpy,math,numpy as np,sys,json
from pathlib import Path
from mathutils import Quaternion,Matrix,Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from true_saree import bound_clearance
S=bpy.context.scene;rig=next(o for o in S.objects if o.type=='ARMATURE');body=next(o for o in S.objects if o.name.startswith('Lakshmi unique'));hero=next(o for o in S.objects if o.name.endswith('animated geometry'))
cloth=next(o for o in S.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render);shirt=next(o for o in S.objects if o.name.startswith('Lakshmi connected fitted blouse'));bound_clearance(cloth,.020)
def mesh(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();vs=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',vs);mat=np.array(e.matrix_world,dtype=np.float64);v=vs.reshape(-1,3)@mat[:3,:3].T+mat[:3,3];fs=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',fs);f=fs.reshape(-1,3);e.to_mesh_clear();return v,f
def bvh(v,f):
 ids,inv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ids].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
names={g.index:g.name for g in body.vertex_groups}
def ids(*tags,threshold=.3):return [v.index for v in body.data.vertices if any(names[g.group].startswith(tags) and g.weight>threshold for g in v.groups)]
handids={sd:ids(sd+'-hand',sd+'-finger-',sd+'-forearm')for sd in 'lr'};armids={sd:ids(sd+'-upper_arm',sd+'-forearm')for sd in 'lr'}
x,f=mesh(hero);kb=bvh(x,f)
P=rig.pose.bones

def pose(angle,orig,shift=Vector((0,0,0)),sd="r"):
 n=sd+"-"
 a,b,h=[orig[n+x] for x in ('upper_arm','forearm','hand')];sh,el,wr=[x.translation.copy() for x in (a,b,h)];l1=(el-sh).length;l2=(wr-el).length;wr+=shift;h=h.copy();h.translation=wr;d=wr-sh;dist=d.length;axis=d.normalized();A=(l1*l1-l2*l2+dist*dist)/(2*dist);radius=math.sqrt(max(0,l1*l1-A*A));C=sh+axis*A;pole=el-C;pole-=axis*axis.dot(pole);pole.normalize();E=C+Quaternion(axis,math.radians(angle))@pole*radius
 # Rotate shoulder relative to original upper-arm; swivel forearm but retain native distal hand matrix.
 def aim(mat,start,end):
  ref=mat.to_quaternion();d=ref@Vector((0,1,0));q= d.rotation_difference((end-start).normalized());m=q.to_matrix().to_4x4()@mat;m.translation=start;return m
 targets={n+'upper_arm':aim(a,sh,E),n+'forearm':aim(b,E,wr),n+'hand':h}
 for n,m in targets.items():
  pb=P[n];pa=pb.parent;pb.matrix_basis=pb.bone.convert_local_to_pose(m,pb.bone.matrix_local,parent_matrix=targets.get(pa.name,orig[pa.name]),parent_matrix_local=pa.bone.matrix_local,invert=True)
 bpy.context.view_layer.update()
 # Matrix equality hand basis to prior orientation check
 return list(E),float((P[sd+'-hand'].matrix.translation-wr).length)

def audit():
 v,f=mesh(body);hb={sd:bvh(v,f[np.any(np.isin(f,handids[sd]),axis=1)]) for sd in 'lr'};ra=bvh(v,f[np.any(np.isin(f,armids['r']),axis=1)]);cb=bvh(*mesh(cloth));sb=bvh(*mesh(shirt));return {'actor':len(hb['r'].overlap(kb)),'interhand':len(hb['r'].overlap(hb['l'])),'saree':len(hb['r'].overlap(cb)),'blouse':len(hb['r'].overlap(sb)),'whole_arm_saree':len(ra.overlap(cb)),'whole_arm_blouse':len(ra.overlap(sb))}
rows=[]
proxy=next(o for o in S.objects if o.name.startswith('Lakshmi master collision reference'))
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def motion(f):
 t=(f-1)/24;rp=smooth((t-.08)/1.16)*(1-smooth((t-4.05)/.90));return -75+15*rp,Vector((0,.025,.020))*(1-rp)
def fullaudit():
 v,f=mesh(body);hb={sd:bvh(v,f[np.any(np.isin(f,handids[sd]),axis=1)]) for sd in 'lr'};a={sd:bvh(v,f[np.any(np.isin(f,armids[sd]),axis=1)]) for sd in 'lr'};cb=bvh(*mesh(cloth));sb=bvh(*mesh(shirt));pb=bvh(*mesh(proxy))
 result={'actor_l':len(hb['l'].overlap(kb)),'actor_r':len(hb['r'].overlap(kb)),'interhand':len(hb['r'].overlap(hb['l'])),'saree_skin':len(cb.overlap(pb)),'blouse_skin':len(sb.overlap(pb)),'cloth_blouse':len(cb.overlap(sb))}
 for sd in 'lr':result.update({sd+'-forearm_saree':len(hb[sd].overlap(cb)),sd+'-forearm_blouse':len(hb[sd].overlap(sb)),sd+'-whole_arm_saree':len(a[sd].overlap(cb)),sd+'-whole_arm_blouse':len(a[sd].overlap(sb))})
 return result

# Actual native action evaluated from independently reopened file.
assert S.render.fps==24 and S.frame_start==1 and S.frame_end==120
assert rig.animation_data.action.name.startswith('Native wrist fixture')
v0,f0=mesh(body);fingerids={(sd,i):ids(f'{sd}-finger-{i}-',threshold=.45)for sd in 'lr' for i in range(1,6)};digitfs={(sd,i):f0[np.all(np.isin(f0,fingerids[(sd,i)]),axis=1)] for sd in 'lr' for i in range(1,6)}
rows=[];prev=None
for f in range(1,121):
 S.frame_set(f);bpy.context.view_layer.update();v,faces=mesh(body);assert len(v)==len(v0) and len(faces)==len(f0)
 digitfs={(sd,i):faces[np.all(np.isin(faces,fingerids[(sd,i)]),axis=1)] for sd in 'lr' for i in range(1,6)}
 r={'frame':f,**fullaudit(),'interdigits':{}}
 for sd in 'lr':
  fs=[digitfs[(sd,i)] for i in range(1,6)];bs=[bvh(v,fi)for fi in fs]
  for i in range(5):
   for j in range(i+1,5):
    n=sum(not bool(set(fs[i][a])&set(fs[j][b])) for a,b in bs[i].overlap(bs[j]))
    if n:r['interdigits'][sd+str(i+1)+'/'+str(j+1)]=n
 ws={sd:list(P[sd+'-hand'].head) for sd in 'lr'};r['delta_mm']={sd:0. if prev is None else 1000*(Vector(ws[sd])-Vector(prev[sd])).length for sd in 'lr'};prev=ws;r['wrist_world']=ws
 r['pass']=not(r['actor_l']+r['actor_r']+r['interhand']+r['saree_skin']+r['blouse_skin']+r['l-forearm_saree']+r['r-forearm_saree']+r['l-forearm_blouse']+r['r-forearm_blouse']+sum(r['interdigits'].values()));rows.append(r)
 print('REPLAY',f,r['pass'],r['actor_l'],r['actor_r'],r['interhand'],r['saree_skin'],r['blouse_skin'],r['interdigits'],r['cloth_blouse'],flush=True)
 if f%12==0:Path('integrated_replay_partial.json').write_text(json.dumps(rows,indent=2))
Path('integrated_replay_qa.json').write_text(json.dumps({'scope':'Exact evaluated native body surface, actual target actor, full skin proxy/garment, exposed hands and forearms, nonadjacent distal digits excluding shared vertex adjacency. Blouse/saree layer intersections are measured separately, not assumed pass.','fps':24,'frames':120,'rows':rows,'failed_frames':[r['frame']for r in rows if not r['pass']]},indent=2))
