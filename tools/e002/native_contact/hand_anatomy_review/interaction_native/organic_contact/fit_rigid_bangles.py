"""Rigid original bangle motion; preserve exact approved mesh. Search actual
skin/cloth/hero proximity in current pose, no resize or hiding."""
import bpy,numpy as np,math,random,json
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
def tree(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
def rigid_search(scene,sd,prev=None,nsearch=320):
 body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in scene.objects if o.name.endswith('animated geometry'));cloth=next(o for o in scene.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in scene.objects if o.name.startswith('Lakshmi connected fitted blouse'));rings=sorted([o for o in scene.objects if o.name.startswith(sd+' aged brass bangle')],key=lambda o:o.name)
 bodytree=tree(*mesh(body));herotree=tree(*mesh(hero));clothtree=tree(*mesh(cloth));shirttree=tree(*mesh(shirt));other=sd=='l' and 'r' or 'l';others=[tree(*mesh(o))for o in scene.objects if o.name.startswith(other+' aged brass bangle')]
 originals=[(o,*mesh(o),o.matrix_world@o.matrix_basis.inverted(),o.location.copy(),o.rotation_euler.copy())for o in rings]
 rng=random.Random(90 if sd=='l' else 91);best=[]
 # Rigid pair displacement in parent bone-local space and optional roll
 # about forearm bone axis; no scaling, tube thickness and spacing are exact.
 def evaluate(p):
  dx,dy,dz,roll=p;score=0;out=[];R=Quaternion((0,1,0),roll).to_matrix()
  for o,v,f,A,loc,rot in originals:
   old=A@Matrix.Translation(loc)@rot.to_matrix().to_4x4();new=A@Matrix.Translation(loc+Vector((dx,dy,dz)))@R.to_4x4()@rot.to_matrix().to_4x4();T=np.asarray(new@old.inverted());V=v@T[:3,:3].T+T[:3,3];bt=tree(V,f)
   crossing=[len(bt.overlap(x))for x in (bodytree,herotree,clothtree,shirttree,*others)]
   gap=1000*min(bodytree.find_nearest(q.tolist())[3]for q in V[::2])
   score+=10*sum(crossing)+abs(min(gap,8)-1.6)+max(0,gap-3.0)*2
   out.append({'name':o.name,'cross':crossing,'nearest_skin_mm':gap})
  score+=.04*1000*np.linalg.norm(p[:3])+.014*abs(math.degrees(roll))
  if prev is not None:score+=.16*1000*np.linalg.norm(np.array(p[:3])-np.array(prev[:3]))+.035*abs(math.degrees(p[3]-prev[3]))
  return {'p':list(p),'score':float(score),'rings':out}
 seeds=[[0,0,0,0]]+([[*prev]]if prev is not None else [])
 # deterministic short axial/radial seeds then stochastic local refinement.
 seeds += [[x,y,z,0]for x in [-.004,0,.004]for y in [-.009,-.004,0,.004,.009]for z in [-.004,0,.004]]
 for it in range(nsearch):
  if it<len(seeds):p=seeds[it]
  elif it<100 or not best or rng.random()<.25:p=[rng.uniform(-.007,.007),rng.uniform(-.014,.014),rng.uniform(-.007,.007),math.radians(rng.uniform(-22,22))]
  else:
   src=rng.choice(best[:min(12,len(best))])['p'];p=[src[j]+rng.gauss(0,.002 if j<3 else .09)for j in range(4)];p=[float(np.clip(p[j],-.012 if j!=1 else -.020,.012 if j!=1 else .020))if j<3 else float(np.clip(p[j],-.45,.45))for j in range(4)]
  row=evaluate(p);best.append(row);best.sort(key=lambda q:q['score']);best=best[:24]
  if it>=25 and best[0]['score']<1.0 and all(sum(x['cross'])==0 for x in best[0]['rings']):break
 return best[0]
def apply_shift(scene,sd,p):
 R=Quaternion((0,1,0),p[3]).to_matrix()
 for o in [o for o in scene.objects if o.name.startswith(sd+' aged brass bangle')]:
  o.location+=Vector(p[:3]);o.rotation_euler=(R@o.rotation_euler.to_matrix()).to_euler()
 bpy.context.view_layer.update()
if __name__=='__main__':
 pass
