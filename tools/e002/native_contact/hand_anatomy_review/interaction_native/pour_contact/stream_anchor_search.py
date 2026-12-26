import bpy,sys,math,numpy as np,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(38);bpy.context.view_layer.update();pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];cup=bpy.data.objects['Buttermilk cup'];PB=bvh(*mesh(pot));LB=bvh(*mesh(lip));CB=bvh(*mesh(cup));N=20;M=10;faces=[]
for k in range(N):
 for j in range(M):a=k*M+j;b=k*M+(j+1)%M;faces.append((a,b,b+M,a+M))
faces.extend([tuple(range(M-1,-1,-1)),tuple(N*M+j for j in range(M))]);# triangulate
F=np.array([tri for p in faces for tri in [(p[0],p[i],p[i+1])for i in range(1,len(p)-1)]])
def geom(start,end,taper):
 dz=max(.025,start.z-end.z);T=math.sqrt(2*dz/9.81);vel=Vector(((end.x-start.x)/T,(end.y-start.y)/T,0));out=[]
 for k in range(N+1):
  u=k/N;tt=T*u;pos=start+vel*tt+Vector((0,0,-.5*9.81*tt*tt));tan=(vel+Vector((0,0,-9.81*max(.01,tt)))).normalized();X=tan.cross(Vector((0,1,0)));X.normalize();Y=tan.cross(X).normalized();rad=.0046*(1-.2*u)*(1+.08*math.sin(u*12.5))*min(1,taper+u*8)
  for j in range(M):a=2*math.pi*j/M;out.append(pos+rad*(X*math.cos(a)+Y*math.sin(a)))
 return np.array(out)
end=cup.matrix_world.translation+Vector((0,0,.04));rank=[]
for x in np.linspace(-.105,-.095,11):
 for z in np.linspace(.172,.184,13):
  for t in [.15,.25,.4,.6,1.]:
   start=pot.matrix_world@Vector((x,0,z));V=geom(start,end,t);SB=bvh(V,F);cross=len(SB.overlap(PB))+len(SB.overlap(LB))+len(SB.overlap(CB));gap=LB.find_nearest(start)[3]*1000
   if not cross:rank.append((gap,x,z,t))
rank.sort();print('CLEAN',rank[:12],flush=True)
if rank:json.dump({'gap_mm':rank[0][0],'spout':list(rank[0][1:3]),'start_taper':rank[0][3]},open('stream_anchor_candidate.json','w'),indent=2)
