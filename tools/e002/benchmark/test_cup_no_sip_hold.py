"""Static native end-of-handoff pose candidates only. No sip in canonical S2 B3."""
import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;s.frame_set(52);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];body=bpy.data.objects['Lakshmi unique elderly female body'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];milk=bpy.data.objects['Buttermilk inside cup'];bang=[o for o in s.objects if 'aged brass bangle'in o.name]
E0=capture(r);K0=capture(kr);eb=basis_capture(r);kb=basis_capture(kr);C=cup.matrix_world.copy();MC=milk.matrix_world.copy();HREL=C.inverted()@K0['FarHand']
for ob in (r,kr,cup,milk):
 if ob.animation_data:ob.animation_data.action=None
if milk.data.shape_keys and milk.data.shape_keys.animation_data:milk.data.shape_keys.animation_data.action=None
# Exact source held grip maintained under rigid transforms. Keep all no-sip liquid mesh and bands.
def audit():
 v,f=mesh(body);kv,kf=mesh(hero);B=bvh(v,f);K=bvh(kv,kf);Q=bvh(*mesh(proxy));SC=bvh(*mesh(cloth));SH=bvh(*mesh(shirt));CB=bvh(*mesh(cup));PB=bvh(*mesh(pot));LB=bvh(*mesh(lip));MB=bvh(*mesh(milk))
 pairs={'actor':len(B.overlap(K)),'skin_saree':len(Q.overlap(SC)),'skin_blouse':len(Q.overlap(SH)),'saree_hero':len(SC.overlap(K)),'blouse_hero':len(SH.overlap(K)),'cup_elder':len(CB.overlap(B)),'cup_hero':len(CB.overlap(K)),'cup_pot':len(CB.overlap(PB))+len(CB.overlap(LB)),'cup_cloth':len(CB.overlap(SC))+len(CB.overlap(SH)),'milk_eld':len(MB.overlap(B)),'milk_hero':len(MB.overlap(K))}
 R=[]
 for o in bang:
  q=bvh(*mesh(o));R.append(q);pairs['ring_skin']=pairs.get('ring_skin',0)+len(q.overlap(B));pairs['ring_hero']=pairs.get('ring_hero',0)+len(q.overlap(K));pairs['ring_cloth']=pairs.get('ring_cloth',0)+len(q.overlap(SC))+len(q.overlap(SH));pairs['ring_cup']=pairs.get('ring_cup',0)+len(q.overlap(CB))
 pairs['ring_ring']=sum(len(R[i].overlap(R[j]))for i in range(len(R))for j in range(i+1,len(R)))
 return pairs
rows=[];best=None
for delta in [(-.025,-.020,-.018),(-.045,-.030,-.025),(-.065,-.035,-.040),(-.035,-.045,-.015),(-.015,-.055,-.020)]:
 good=True;score=0;trial=[]
 for u in [.25,.5,.75,1.0]:
  restore(r,eb);restore(kr,kb);M=C.copy();M.translation+=Vector(delta)*u;H=M@HREL
  A=solve_arm(kr,'Far',H,K0,limit=52)
  if not A:good=False;break
  apply_absolute(kr,A[0]);cup.matrix_world=M;milk.matrix_world=M@C.inverted()@MC;bpy.context.view_layer.update()
  a=audit();score+=sum(a.values());trial.append({'u':u,'wrist_deg':A[1],'over':a});print('CUP_HOLD_PROBE',delta,u,sum(a.values()),a,flush=True)
 rows.append({'delta':delta,'solved':good,'score':score,'samples':trial})
 if good and score==0:
  best=delta;break
(P/'cup_no_sip_hold_probe.json').write_text(json.dumps({'best':best,'trials':rows,'base_frame':52,'source_frame_scope':[18,89]},indent=2))
if best is None:print('NO_SIP_HOLD_PROBE_BLOCKED',flush=True);raise SystemExit
# Camera reference: load original frame60 camera, but source actors remain snapshot from tested end.
s.frame_set(60);bpy.context.view_layer.update();cam=s.camera;cm=cam.matrix_world.copy();ln=cam.data.lens;cam.animation_data_clear();cam.data.animation_data_clear();cam.matrix_world=cm;cam.data.lens=ln
restore(r,eb);restore(kr,kb);M=C.copy();M.translation+=Vector(best);A=solve_arm(kr,'Far',M@HREL,K0,limit=52);apply_absolute(kr,A[0]);cup.matrix_world=M;milk.matrix_world=M@C.inverted()@MC;bpy.context.view_layer.update()
s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=6;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.filepath=str(P/'Cup_No_Sip_End_Still.png');bpy.ops.render.render(write_still=True)
