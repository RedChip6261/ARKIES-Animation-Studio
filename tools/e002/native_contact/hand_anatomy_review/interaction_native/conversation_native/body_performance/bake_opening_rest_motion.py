"""D01/D02 opening-specific rest-blocking motion. Pose correction from actual verified f15 candidate.
Only right elder and far hero arm channels replaced; V2 free-hand, neck/head/face and other channels remain.
Static local garment clearance weights reused exactly. No thread or cup interaction in this scene."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;s=bpy.context.scene
E=bpy.data.objects['Lakshmi armature'];H=bpy.data.objects['Krishna actual source native rig']
txt=(P/'bake_body_v2.py').read_text();primitives=txt[txt.index('def V('):txt.index('# Source D01')].replace('def two(r,names,target,old,ch,twist=0):','def two(r,names,target,old,ch,twist=0,pole=None):').replace('p=old[F][2]-A','p=(old[F][2] if pole is None else V(pole))-A');exec(primitives)
resttxt=(P/'test_rest_blocking_v3.py').read_text();exec(resttxt[resttxt.index('def orient('):resttxt.index('# Geometry-level')])
frames=[1,14,15,28,50,72,88,108,128,129,146,155,176,191,192,207,216]
base={}
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update()
 base[f]={r.name:{b.name:(b.matrix_basis.copy(),b.matrix.copy(),b.head.copy(),b.tail.copy())for b in r.pose.bones}for r in(E,H)}
edits={E.name:['r-upper_arm','r-forearm','r-hand'],H.name:['FarUpperArm','FarForearm','FarHand']}
for r in(E,H):
 a=r.animation_data.action;a.use_fake_user=True;r.animation_data.action=a.copy();r.animation_data.action.name='Opening scene specific arm rest '+r.name
 for fc in list(r.animation_data.action.fcurves):
  if any(fc.data_path.startswith('pose.bones["'+n+'"].')for n in edits[r.name]):r.animation_data.action.fcurves.remove(fc)
rows=[]
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update()
 for r in(E,H):
  for n,(m,*_)in base[f][r.name].items():r.pose.bones[n].matrix_basis=m
 bpy.context.view_layer.update();eo=base[f][E.name];ho=base[f][H.name];hc={};ec={}
 # Stable lap contact: no open palm awaiting the thread. Right elder stays relaxed alongside waist.
 e=two(H,('FarUpperArm','FarForearm','FarHand'),V((-.41,-.25,.707)),ho,hc,pole=(-.58,-.03,.82))
 ha=orient(H,ho,hc,'FarHand',(-.05,-.94,-.33),(-1,0,0),ho['FarDigit3_0'][2]-ho['FarDigit0_0'][2])
 q=two(E,('r-upper_arm','r-forearm','r-hand'),V((-.08,-.255,.82)),eo,ec,pole=(-.065,-.105,.945))
 ea=orient(E,eo,ec,'r-hand',(.12,-.15,-.98))
 apply(H,ho,hc,f);apply(E,eo,ec,f);bpy.context.view_layer.update()
 rows.append({'frame':f,'wrist_max_solver_error_mm':1000*max(e,q),'hero_wrist_bend_deg':ha,'elder_wrist_bend_deg':ea,'head_gap_mm':1000*(E.pose.bones['head'].head-E.pose.bones['neck'].tail).length});print('REST_ANCHOR',rows[-1],flush=True)
for r in(E,H):
 for fc in r.animation_data.action.fcurves:
  if any(fc.data_path.startswith('pose.bones["'+n+'"].')for n in edits[r.name]):
   for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
# Apply verified same exact per-vertex paired local correction, not a general global inflation.
for name,data in json.loads((P/'approved_static_clearance_weights.json').read_text()).items():
 o=bpy.data.objects[name];assert len(o.data.vertices)==data['vertices'];g=o.vertex_groups.new(name=data['group'])
 for j,w in data['weight'].items():g.add([int(j)],w,'REPLACE')
 m=o.modifiers.new(data['group'],'DISPLACE');m.direction='NORMAL';m.mid_level=0;m.vertex_group=g.name;m.strength=data['strength'];bpy.context.view_layer.objects.active=o
 while o.modifiers.find(m.name)>o.modifiers.find(data['insert_before']):bpy.ops.object.modifier_move_up(modifier=m.name)
s.frame_set(15);bpy.context.view_layer.update();(P/'opening_rest_motion_authoring.json').write_text(json.dumps(rows,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Opening_Rest_Motion_Candidate.blend'))
