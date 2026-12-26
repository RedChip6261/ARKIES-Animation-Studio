"""Release a late index/thumb contact by actual articulated opening, not an
unphysical translation through the other actor. Diagnose exact colliding faces."""
import bpy,numpy as np,math,json,sys
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from elder_native_pose import capture,basis_capture,restore
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));B=r.data.bones
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
def BV(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
names={g.index:g.name for g in body.vertex_groups};hand=[v.index for v in body.data.vertices if sum(g.weight for g in v.groups if names[g.group].startswith(('l-hand','l-finger-')))>.45]
W=B['l-hand'].head_local;M=B['l-finger-3-1'].head_local;I=B['l-finger-2-1'].head_local;L=B['l-finger-5-1'].head_local;Y=(M-W).normalized();X=I-L;X-=Y*X.dot(Y);X.normalize();Z=X.cross(Y).normalized();palmar=Z*(1 if(B['l-finger-1-3'].tail_local-W).dot(Z)>0 else -1)
def extend(fi,deg,mode='all'):
 for j,fac in [(1,.65),(2,1.),(3,.35)]:
  if mode=='pip'and j!=2:continue
  if mode=='mcp'and j!=1:continue
  if mode=='dip'and j!=3:continue
  b=r.pose.bones[f'l-finger-{fi}-{j}'];axis=(b.bone.tail_local-b.bone.head_local).normalized().cross(palmar).normalized();local=b.bone.matrix_local.to_quaternion().inverted()@axis;b.rotation_quaternion=b.rotation_quaternion@Quaternion(local,math.radians(-deg*fac))
 bpy.context.view_layer.update()
rows=[]
for fr in (92,93):
 s.frame_set(fr);bpy.context.view_layer.update();base=basis_capture(r);v,f=mesh(body);kv,kf=mesh(hero);K=BV(kv,kf);pairs=BV(v,f).overlap(K);ncount={};hc={}
 for a,b in pairs:
  for k in f[a]:
   for g in body.data.vertices[int(k)].groups:
    if g.weight>.3:ncount[names[g.group]]=ncount.get(names[g.group],0)+1
  for q in kf[b]:
   bucket='yarn' if 27117<=q<=27228 else 'hero_skin';hc[bucket]=hc.get(bucket,0)+1
 print('PENETRATION',fr,ncount,hc,flush=True)
 digit=2 if any('finger-2' in n for n in ncount) else 1
 for mode,deg in [('all',3),('all',5),('all',8),('all',12),('pip',5),('pip',10),('mcp',5),('mcp',10),('dip',8),('all',-3),('all',-6)]:
  restore(r,base);extend(digit,deg,mode);v,f=mesh(body);a=len(BV(v,f).overlap(K));sf=f[np.all(np.isin(f,hand),axis=1)];h=BV(v,sf);selfp=sum(i<j and not set(sf[i])&set(sf[j])for i,j in h.overlap(h));row={'frame':fr,'digit':digit,'mode':mode,'deg':deg,'actor':a,'self':selfp};rows.append(row);print('OPEN',row,flush=True)
  if a==selfp==0:break
Path('release_finger_scan.json').write_text(json.dumps(rows,indent=2))
