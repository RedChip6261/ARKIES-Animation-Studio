import bpy,numpy as np,math,json,sys
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from scipy.optimize import differential_evolution, minimize
from scipy.spatial.transform import Rotation
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update()
E=bpy.data.objects['Lakshmi armature'];K=bpy.data.objects['Krishna actual source native rig'];eBody=bpy.data.objects['Lakshmi unique elderly female body'];kBody=next(o for o in s.objects if o.name.endswith('animated geometry'))
C=bpy.data.objects['Buttermilk cup'];P=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip']
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.array([a.co[:] for a in m.vertices]);f=np.array([a.vertices[:] for a in m.loop_triangles]);ev.to_mesh_clear();return v,f
def bvh(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
def save_hand(r,body,sd):
 is_e=r==E;n=sd+'-hand'if is_e else sd+'Hand';h=r.pose.bones[n];v,f=mesh(body);M=np.array(h.matrix.inverted()@body.matrix_world);v=v@M[:3,:3].T+M[:3,3];names={g.index:g.name for g in body.vertex_groups}
 prefixes=[f'{sd}-finger-{i}-'for i in range(1,6)] if is_e else [f'{sd}Digit{i}_'for i in range(5)];pref=prefixes+[n];groups=[]
 for p in pref:groups.append(np.array([a.index for a in body.data.vertices if sum(g.weight for g in a.groups if names[g.group].startswith(p))>.40],dtype=int))
 allhand=np.unique(np.concatenate(groups));faces=f[np.any(np.isin(f,allhand),axis=1)];return v,faces,groups
# hull profile used only for fast ranking; actual exact triangles decide.
profiles={'cup':(np.array([0,.002,.009,.018,.069,.088,.092,.096]),np.array([.028,.028,.031,.037,.049,.045,.052,.051])),'pot':(np.array([0,.004,.015,.069,.08,.122,.15,.153,.19,.192]),np.array([.053,.053,.061,.082,.081,.077,.039,.044,.051,.045]))}
# Contact against support palm or side. Native fingers unchanged; choose grip by actual mesh.
requests=[('elder_l_cup',E,eBody,'l',C,None,'cup'),('elder_r_pot',E,eBody,'r',P,lip,'pot'),('krishna_far_cup',K,kBody,'Far',C,None,'cup')]
res={}
for label,r,body,sd,prop,extra,typ in requests:
 v,f,groups=save_hand(r,body,sd); hb=bvh(v,f);ids=np.unique(f);V=v[ids];subs=[v[g[::max(1,len(g)//180)]]for g in groups];pv,pf=mesh(prop)
 if extra:
  ev,ef=mesh(extra);pf=np.concatenate([pf,ef+len(pv)]);pv=np.concatenate([pv,ev])
 zz,rr=profiles[typ];height=zz[-1]; allV=V[::max(1,len(V)//900)]
 def dist(points,R,t):
  q=(points-t)@R;z=q[:,2];rad=np.linalg.norm(q[:,:2],axis=1);radial=rad-np.interp(z,zz,rr);gap=np.maximum.reduce([radial,-z,z-height]);return gap
 def fun(x):
  R=Rotation.from_rotvec(x[3:]).as_matrix();t=x[:3];d=dist(allV,R,t);p=np.minimum(d-.0008,0);pen=1000*np.mean(p*p)+100*np.max(np.abs(p))**2
  gaps=np.array([np.min(abs(dist(g,R,t))) for g in subs]);
  # Encourage actual support at palm and thumb plus two fingers, not hovering.
  # Cup has natural base hold; pot side/neck support restricted to plausible hand center.
  thumb=0 if r==E else 4; target=np.sort(np.delete(gaps[:5],thumb));center=t+R[:,2]*(.055 if typ=='cup' else .115); palm_sign=-1 if r==E else 1; orient=12*max(0,.025-palm_sign*center[2])**2+4*max(0,abs(center[0])-.055)**2+4*max(0,.035-center[1],center[1]-.14)**2; cost=2*gaps[5]**2+3*gaps[thumb]**2+target[0]**2+target[1]**2+.6*target[2]**2+.18*target[3]**2+orient
  return pen+cost
 bounds=[(-.13,.13),(-.07,.20),(-.16,.16),(-math.pi,math.pi),(-math.pi,math.pi),(-math.pi,math.pi)]
 best=[]
 for seed in range(3):
  o=differential_evolution(fun,bounds,maxiter=110,popsize=12,seed=seed,tol=.005,polish=True,workers=1);x=o.x;R=Rotation.from_rotvec(x[3:]).as_matrix();t=x[:3];vv=pv@R.T+t;pb=bvh(vv,pf);over=len(hb.overlap(pb));g=[min(pb.find_nearest(q.tolist())[3]for q in v[i]) for i in groups];print('TRY',label,seed,o.fun,over,[round(a*1000,1)for a in g],flush=True);best.append(dict(x=x.tolist(),matrix=np.pad(R,((0,1),(0,1))).tolist(),t=t.tolist(),cost=float(o.fun),over=over,gaps=g))
 for d in best:d['matrix'][3][3]=1;[d['matrix'][i].__setitem__(3,d['t'][i])for i in range(3)]
 res[label]=best;json.dump(res,open('palmar_grip_candidates.json','w'),indent=2)
