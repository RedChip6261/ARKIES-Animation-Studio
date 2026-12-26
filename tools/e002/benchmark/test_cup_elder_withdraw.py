import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];milk=bpy.data.objects['Buttermilk inside cup'];bang=[o for o in s.objects if 'aged brass bangle'in o.name]
src=(P/'test_cup_no_sip_hold.py').read_text();exec(src[src.index('def audit():'):src.index('rows=[];best')])
rows=[];best=None
for offset in [(.025,-.015,-.015),(.035,-.020,-.025),(.020,-.035,-.025),(.045,-.025,-.010),(.028,-.010,-.025)]:
 results=[];ok=True
 for f in [55,59,62,65,67,70,73,80,89]:
  s.frame_set(f);bpy.context.view_layer.update();E0=capture(r);H=E0['l-hand'].copy();t=min(1,max(0,(f-52)/11));u=t*t*(3-2*t);H.translation+=Vector(offset)*u
  A=solve_arm(r,'l',H,E0,limit=46)
  if not A:ok=False;break
  apply_absolute(r,A[0]);a=audit();results.append({'frame':f,'wrist_deg':A[1],'over':a});print('ELDER_WITHDRAW',offset,f,sum(a.values()),{k:v for k,v in a.items()if v},flush=True)
  if any(a.values()):ok=False;break
 rows.append({'offset':offset,'passed':ok,'results':results})
 if ok:best=offset;break
(P/'cup_elder_withdraw_probe.json').write_text(json.dumps({'best':best,'trials':rows},indent=2))
print('ELDER_WITHDRAW_BEST',best,flush=True)
