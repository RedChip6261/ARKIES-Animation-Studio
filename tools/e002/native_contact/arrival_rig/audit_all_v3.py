import bpy,numpy as np,sys,json,pathlib,time
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.path.insert(0,'/workspace/scratch/06e52428a14f/anatomy2/motion')
from native_krishna import get_components
OUT=pathlib.Path(__file__).parent;s=bpy.context.scene;h=bpy.data.objects['E002 / 008 • animated geometry']
co=get_components(h,'01 krishna / costume');arm=get_components(h,'01 krishna / arms')
def ev(o):
 eo=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=eo.to_mesh();m.calc_loop_triangles()
 xyz=np.array([eo.matrix_world@p.co for p in m.vertices]);f=np.array([p.vertices[:] for p in m.loop_triangles],dtype=np.int32);eo.to_mesh_clear();return xyz,f
_,tri=ev(h)
def comp(ids):return np.concatenate([co[i]for i in ids])
def prep(ids):
 ids=np.sort(np.asarray(ids));sub=tri[np.all(np.isin(tri,ids),axis=1)]
 return ids,np.searchsorted(ids,sub)
names={'n':prep(co[7]),'f':prep(co[15]),'ns':prep(co[6]),'fs':prep(co[14]),'nf':prep(comp(range(6))),'ff':prep(comp(range(8,14))),'lower':prep(comp(range(16))),'hands':prep(np.concatenate(arm))}
def prep_bvh(xyz,ids,f):return BVHTree.FromPolygons(xyz[ids].tolist(),f.tolist(),all_triangles=True),f
def count(a,b):return len(a[0].overlap(b[0]))
def selfcount(a):
 f=a[1];return sum(1 for i,j in a[0].overlap(a[0])if i<j and not(set(f[i])&set(f[j])))
# fixed courtyard step geometry, avoid interpreting planted floor plane as collision.
env=[o for o in s.objects if o.type=='MESH' and (o.name.startswith('Continuous veranda masonry base')or o.name.startswith('Veranda capstone')or o.name.startswith('Staggered red stone riser'))]
vs=[];fs=[];k=0
for o in env:
 a,b=ev(o);vs.extend(a.tolist());fs.extend((b+k).tolist());k+=len(a)
eb=(BVHTree.FromPolygons(vs,fs,all_triangles=True),fs)
elder=bpy.data.objects['Lakshmi master collision reference • full unmasked skin'];s.frame_set(1);v,f=ev(elder);elderb=(BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True),f)
rec=[];start=time.time();r=bpy.data.objects['Krishna actual source native rig']
for i in range(1,37):
 s.frame_set(i);xyz,_=ev(h);b={n:prep_bvh(xyz,*p)for n,p in names.items()}
 rec.append(dict(frame=i,dhoti_self_near=selfcount(b['n']),dhoti_self_far=selfcount(b['f']),dhoti_cross=count(b['n'],b['f']),dhoti_shin_pairs=sum(count(b[a],b[z])for a in ('n','f')for z in ('ns','fs')),dhoti_foot_pairs=sum(count(b[a],b[z])for a in ('n','f')for z in ('nf','ff')),step_pairs=count(b['lower'],eb),hand_lower_pairs=count(b['hands'],b['lower']),elder_lower_pairs=count(b['lower'],elderb),near_floor_min_m=float(xyz[comp(range(6)),2].min()),far_floor_min_m=float(xyz[comp(range(8,14)),2].min()),near_ankle=list(r.pose.bones['NearFoot'].head),far_ankle=list(r.pose.bones['FarFoot'].head),near_thigh=r.pose.bones['NearThigh'].length,near_shin=r.pose.bones['NearShin'].length,far_thigh=r.pose.bones['FarThigh'].length,far_shin=r.pose.bones['FarShin'].length))
 if i%6==0:print('audited',i,round(time.time()-start,1),flush=True)
json.dump(rec,open(OUT/'arrival_v3_all36_geometry.json','w'),indent=2)
print('summary',json.dumps({k:max(a[k]for a in rec) for k in ['dhoti_self_near','dhoti_self_far','dhoti_cross','dhoti_shin_pairs','dhoti_foot_pairs','step_pairs','hand_lower_pairs','elder_lower_pairs']}),flush=True)
