"""Native fixed-link reach search for placing held vessels onto existing stool.
No final release assumed; all candidate support/actor collision checks reported."""
import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'))
from vessel_pose import *
from elder_native_pose import pelvis_sink,lean
s=bpy.context.scene;s.frame_set(96);bpy.context.view_layer.update()
r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];stool=bpy.data.objects['Buttermilk work stool'];milk=bpy.data.objects['Buttermilk inside cup'];lip=bpy.data.objects['Pitcher lip'];handle=bpy.data.objects['Pitcher handle'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);hero=next(o for o in s.objects if o.name.endswith('animated geometry'))
E=capture(r);eb=basis_capture(r);C0=cup.matrix_world.copy();P0=pot.matrix_world.copy()
CG=C0.inverted()@E['l-hand'];PG=P0.inverted()@E['r-hand']
origact=r.animation_data.action;r.animation_data.action=None
# Detach props temporarily; hold exact original world transforms. All edits isolated.
for o in [cup,pot]:
 if o.animation_data:o.animation_data.action=None
hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o.type not in ('ARMATURE','EMPTY'):o.hide_viewport=True
bpy.context.view_layer.update()
def mat(center,yaw):
 m=Quaternion(Vector((0,0,1)),math.radians(yaw)).to_matrix().to_4x4();m.translation=Vector(center);return m
def posture(q):
 restore(r,eb)
 if q['sink']>0:pelvis_sink(r,q['sink'],E,Vector(q['direction']),shift=q['shift'])
 lean(r,q['bend'],Vector(q['direction']))
def hand_target(M,G):return M@G
def score(q,L,R,C,V):
 return abs(L[1])+abs(R[1])+q['bend']*.4+q['sink']*120+(C.translation-C0.translation).length*70+(V.translation-P0.translation).length*70
# Keep both vessels a minimum 24mm above stool while still securely held; later
# actual release/table contact must be separately solved. Fixed stool, no camera cheat.
best=[]
for direction in [(0,-1,0),(-.35,-1,0),(.5,-1,0)]:
 for bend in [24,34,44,54]:
  for sink in [0,.045,.075]:
   q={'direction':direction,'bend':bend,'sink':sink,'shift':.02 if sink else 0}
   try:posture(q)
   except ValueError:continue
   O=capture(r)
   # Native original stool bounds x[-.042,.388], y[-.75,-.47], z=.6525.
   # Pot and cup centers separated by realistic radii/handles, side-by-side.
   cs=[];ps=[]
   for x in [.18,.23,.28,.32]:
    for y in [-.53,-.60,-.67]:
     for yaw in [-60,-30,0,30,60]:
      M=mat((x,y,.681),yaw);H=hand_target(M,CG);L=solve_arm(r,'l',H,O,limit=42)
      if L:cs.append((M,L,x,y,yaw))
   for x in [.05,.095,.14]:
    for y in [-.53,-.60,-.67]:
     for yaw in [-180,-150,-120]:
      M=mat((x,y,.681),yaw);H=hand_target(M,PG);R=solve_arm(r,'r',H,O,limit=42)
      if R:ps.append((M,R,x,y,yaw))
   for C,L,cx,cy,ca in cs:
    for V,R,px,py,pa in ps:
     if math.hypot(cx-px,cy-py)<.175:continue
     best.append((score(q,L,R,C,V),q,C.copy(),V.copy(),L[1],R[1],ca,pa))
   print('REACH',q,len(cs),len(ps),'total',len(best),flush=True)
best.sort(key=lambda item:item[0])
print('REACH TOTAL',len(best),flush=True)
# Actual geometry on diverse shortlisted posture & placement positions, not just reach.
# Keep body/cloth/hero and props visible for evaluator; original other mesh assets
# hidden only to accelerate diagnostics. Fixed arm contact relative transform exact.
for o in [cup,pot,lip,handle,body,proxy,shirt,cloth,hero,stool,milk]:
 o.hide_viewport=False
bpy.context.view_layer.update()
def overlaps(A,B):
 av,af=A;bv,bf=B;mn=av.min(0)-1e-7;mx=av.max(0)+1e-7;q=bv[bf];f=bf[(q.max(1)>=mn).all(1)&(q.min(1)<=mx).all(1)];return len(bvh(av,af).overlap(bvh(bv,f)))if len(f)else 0
rows=[];seen=set()
for sc,q,C,V,la,ra,ca,pa in best:
 tag=(round(C.translation.x,2),round(C.translation.y,2),round(V.translation.x,2),round(V.translation.y,2),q['bend'],q['sink'])
 if tag in seen:continue
 seen.add(tag)
 try:posture(q)
 except ValueError:continue
 O=capture(r);L=solve_arm(r,'l',C@CG,O,limit=42);R=solve_arm(r,'r',V@PG,O,limit=42)
 if not L or not R:continue
 apply_absolute(r,{**L[0],**R[0]});cup.matrix_world=C;pot.matrix_world=V;bpy.context.view_layer.update()
 vs={o.name:mesh(o)for o in [cup,pot,lip,handle,body,proxy,shirt,cloth,hero,stool,milk]}
 B=vs[body.name];Q=vs[proxy.name];K=vs[hero.name];S=vs[stool.name];CL=vs[cloth.name];SH=vs[shirt.name];CM=vs[cup.name];PM=vs[pot.name];LM=vs[lip.name];HM=vs[handle.name];MM=vs[milk.name]
 ov={'actor':overlaps(B,K),'skin_pallu':overlaps(Q,CL),'skin_blouse':overlaps(Q,SH),'garment_hero':overlaps(CL,K)+overlaps(SH,K),'cup_elder':overlaps(CM,B),'pot_elder':overlaps(PM,B)+overlaps(LM,B)+overlaps(HM,B),'vessel_hero':overlaps(CM,K)+overlaps(PM,K)+overlaps(LM,K)+overlaps(HM,K),'vessel_vessel':overlaps(CM,PM)+overlaps(CM,LM)+overlaps(CM,HM),'vessel_cloth':sum(overlaps(M,N)for M in [CM,PM,LM,HM]for N in [CL,SH]),'stool_body':overlaps(S,B)+overlaps(S,K)+overlaps(S,CL)+overlaps(S,SH),'stool_vessel':sum(overlaps(S,M)for M in [CM,PM,LM,HM]),'milk_actor':overlaps(MM,B)+overlaps(MM,K)}
 row={'posture':q,'cup': [list(a)for a in C],'pot':[list(a)for a in V],'wrist_deg':[L[1],R[1]],'wrist_world':[list((C@CG).translation),list((V@PG).translation)],'overlaps':ov,'sum':sum(ov.values()),'score':sc}
 rows.append(row);print('ACTUAL',len(rows),row,flush=True)
 if row['sum']==0 or len(rows)>=24:break
(P/'stool_preplacement_candidates.json').write_text(json.dumps(rows,indent=2))
print('RESULT',len(rows),'clean',sum(x['sum']==0 for x in rows),'minimum',min((x['sum']for x in rows),default=None),flush=True)
