"""Fit approved rigid band pairs for new native vessel actions, never resize or hide."""
import bpy,sys,math,json,numpy as np,random
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];mode='pour'if '--pour'in sys.argv else 'handoff';sample=[1,5,10,18,25,35,48,60,70,83,90,96]if mode=='pour'else [1,12,24,35,40,48,55,68,82,95,112,130,s.frame_end];sample=sorted(set(x for x in sample if s.frame_start<=x<=s.frame_end));data={sd:[]for sd in 'lr'}
for f in sample:
 s.frame_set(f);bpy.context.view_layer.update();trees=[bvh(*mesh(x))for x in [body,hero,cloth,shirt,cup,pot,lip]]
 for sd in 'lr':
  rings=sorted([o for o in s.objects if o.name.startswith(sd+' aged brass bangle')],key=lambda o:o.name);orig=[(o,*mesh(o),o.matrix_world@o.matrix_basis.inverted(),o.location.copy(),o.rotation_euler.copy())for o in rings];data[sd].append((f,trees,orig))
print('Cached',sample,flush=True)
result={}
for sd in 'lr':
 def evaluate(p):
  R=Quaternion((0,1,0),p[3]).to_matrix();score=0.;bad=0;g=[]
  for f,trees,orig in data[sd]:
   for o,v,faces,A,loc,rot in orig:
    old=A@Matrix.Translation(loc)@rot.to_matrix().to_4x4();new=A@Matrix.Translation(loc+Vector(p[:3]))@R.to_4x4()@rot.to_matrix().to_4x4();T=np.array(new@old.inverted());V=v@T[:3,:3].T+T[:3,3];B=bvh(V,faces);cross=sum(len(B.overlap(x))for x in trees);bad+=cross;gap=1000*min(trees[0].find_nearest(q.tolist())[3]for q in V[::3]);g.append(gap);score+=50*cross+abs(min(gap,8)-1.35)+max(0,gap-3.2)*2
  score+=.1*1000*np.linalg.norm(p[:3])+.015*abs(math.degrees(p[3]));return score,bad,g
 rng=random.Random(405 if sd=='r'else 406);best=[];seeds=[[0,0,0,0]]+[[x,y,z,0]for x in [-.004,0,.004]for y in [-.010,-.006,0,.006,.010]for z in [-.004,0,.004]]
 for it in range(150):
  if it<len(seeds):p=seeds[it]
  elif it<75 or rng.random()<.25:p=[rng.uniform(-.007,.007),rng.uniform(-.014,.014),rng.uniform(-.007,.007),math.radians(rng.uniform(-20,20))]
  else:
   a=rng.choice(best[:min(8,len(best))]);p=[a[1][i]+rng.gauss(0,.0018 if i<3 else .06)for i in range(4)]
  sc,bad,g=evaluate(p);best.append((sc,p,bad,g));best.sort(key=lambda q:q[0]);best=best[:12]
  if it%20==0:print('FIT',sd,it,best[0][:3],flush=True)
  if it>45 and best[0][2]==0 and max(best[0][3])<3.5:break
 sc,p,bad,g=best[0];result[sd]={'shift':p,'crossings':bad,'gap_mm':[min(g),max(g)],'sample_frames':sample};print('BEST',sd,result[sd],flush=True)
 if bad:continue
 R=Quaternion((0,1,0),p[3]).to_matrix()
 for o in [o for o in s.objects if o.name.startswith(sd+' aged brass bangle')]:o.location+=Vector(p[:3]);o.rotation_euler=(R@o.rotation_euler.to_matrix()).to_euler()
json.dump(result,open(mode+'_bands_fit.json','w'),indent=2);bpy.context.view_layer.update();s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(Path('E002_'+('Native_Pour'if mode=='pour'else 'Cup_Handoff_Sip')+'_Bangle_Review.blend').resolve()),compress=True)
