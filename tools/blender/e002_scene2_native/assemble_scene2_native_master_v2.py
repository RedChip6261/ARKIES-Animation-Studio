"""Native Scene2 source-only editorial master. No movie render.
Base portrait/acting scene f1–1080 then exact 3s canonical no-sip handoff f18–89 plus 2s final hold.
The cup pickup transition before source f18 remains an explicit editorial continuity gate."""
import bpy,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;base=bpy.context.scene;base.name='E002 S2 courtyard portrait and narrative acting';base.frame_set(1080);bpy.context.view_layer.update()
shrine_objs=[o for o in base.objects if o.name.startswith(('Scene2','Exact inherited father portrait painting','Candidate painted father hand','Portrait finger brush line','Original-style sleeve edge','Portrait wooden rear stay'))]
shrine_mats={o.name:o.matrix_world.copy()for o in shrine_objs}
source=P.parent/'benchmark_e002/E002_Cup_Handoff_NoSip_Directed_V2_Candidate.blend';assert source.is_file()
with bpy.data.libraries.load(str(source),link=False)as (fr,to):
 print('Available handoff scenes',fr.scenes,flush=True);to.scenes=fr.scenes[:1]
handoff=to.scenes[0];handoff.name='E002 S2 canonical no-sip handoff and final hold'
# Exact shrine continuity in the second scene: duplicate objects but share geometry/material and
# freeze the authored final frame transform (last portrait pose after straightening).
for original in shrine_objs:
 x=original.copy()
 if original.data:x.data=original.data
 x.parent=None;x.animation_data_clear();handoff.collection.objects.link(x);x.matrix_world=shrine_mats[original.name];x.name='S2 handoff shared shrine | '+original.name
# Native 24fps handoff action integer samples unchanged; retain original action fake user.
def pack_action(owner):
 if not owner.animation_data or not owner.animation_data.action:return 0.
 a=owner.animation_data.action;a.use_fake_user=True;b=a.copy();owner.animation_data.action=b;b.name='S2 hold cup after frame89 | '+owner.name
 maxerr=0.
 for fc,old in zip(b.fcurves,a.fcurves):
  vals=[float(old.evaluate(i))for i in range(18,90)];times=list(range(18,90))+[137];values=vals+[vals[-1]]
  fc.keyframe_points.clear();fc.keyframe_points.add(len(times));fc.keyframe_points.foreach_set('co',np.asarray(list(zip(times,values)),np.float32).ravel())
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
  fc.extrapolation='CONSTANT';fc.update()
  maxerr=max(maxerr,max(abs(fc.evaluate(j)-vals[j-18])for j in range(18,90)))
 return maxerr
bpy.context.window.scene=handoff
owners=[];seen=set()
for o in list(handoff.objects):
 for dat in [o,getattr(o,'data',None),getattr(getattr(o,'data',None),'shape_keys',None)]:
  if dat is not None and hasattr(dat,'as_pointer') and dat.as_pointer()not in seen:
   seen.add(dat.as_pointer());owners.append(dat)
errs=[pack_action(o)for o in owners if hasattr(o,'animation_data')]
err=max(errs,default=0.0);assert err<2e-6,err
handoff.frame_start=18;handoff.frame_end=137;handoff.render.fps=24;handoff.render.fps_base=1;handoff.render.use_sequencer=False
# Verify actual final held cup world transform exactly matches f89 at frame137.
cup=next(o for o in handoff.objects if o.name.startswith('Buttermilk cup'))
kr=next(o for o in handoff.objects if o.type=='ARMATURE'and o.name.startswith('Krishna actual'))
er=next(o for o in handoff.objects if o.type=='ARMATURE'and o.name.startswith('Lakshmi'))
def snap(f):
 handoff.frame_set(f-1);handoff.frame_set(f);bpy.context.view_layer.update();bpy.context.evaluated_depsgraph_get().update()
 return {'cup':np.asarray(cup.matrix_world).tolist(),'krFarHand':np.asarray(kr.pose.bones['FarHand'].matrix).tolist(),'elderLHand':np.asarray(er.pose.bones['l-hand'].matrix).tolist(),'hero_head':list(kr.pose.bones['Head'].head)}
a=snap(89);b=snap(137);hold_error=max(np.max(np.abs(np.asarray(a[z])-np.asarray(b[z])))for z in a);print('HOLD_DIAG',a,b,hold_error,flush=True);assert abs(a['cup'][2][3]-.84)<.00001 and hold_error<1e-6,hold_error
# Native scene strips only, no prerendered video. Exact user audio placed sample-accurately in PCM strip.
master=bpy.data.scenes.new('E002 SCENE2 NATIVE EDIT MASTER 50–100 seconds');master.frame_start=1;master.frame_end=1200;master.render.fps=24;master.render.fps_base=1;master.render.resolution_x=270;master.render.resolution_y=480;master.render.resolution_percentage=100;master.render.use_sequencer=True
sq=master.sequence_editor_create()
x=sq.sequences.new_scene('S2 B1/B2/B3 portrait and dialogue before handoff',base,1,1);x.scene_input='CAMERA';x.frame_final_end=1081
y=sq.sequences.new_scene('S2 B3 native cup exchange 18–89 and held final pose 90–137, no sip',handoff,1,1081);y.scene_input='CAMERA'
assert y.frame_final_start==1081 and y.frame_final_end==1201,(y.frame_final_start,y.frame_final_end)
audio=P/'E002_S2_Original_50s_PCM.wav';snd=sq.sequences.new_sound('Exact D07–D11 original user dialogue PCM',str(audio),2,1);snd.sound.pack();assert snd.frame_final_end==1201,(snd.frame_final_end)
for f,n in [(1,'S2 canonical 50.000 opening portrait'),(352,'S2 canonical 64.633 principal exchange'),(783,'S2 canonical 82.567 response/portrait'),(1081,'95.000 native cup handoff starts'),(1153,'98.000 final cup hold until S3')]:master.timeline_markers.new(n,frame=f)
master['scope']='Candidate source master only. Native portrait/acting and independently scoped handoff integrated; pickup ellipse and matched actor positions across cut require visual continuity review; provisional syllable lips are not forced aligned. No sip; no expensive render. Waiting for cinematic benchmark approval.'
master['canonical_audio_sha256']=hashlib.sha256(audio.read_bytes()).hexdigest()
bpy.context.window.scene=master
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Scene2_NATIVE_MASTER_REVIEW_ONLY.blend'),compress=True)
(P/'scene2_master_receipt.json').write_text(json.dumps({'source_file_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_handoff':str(source.name),'handoff_source_frames':[18,89],'hold_source_frames':[90,137],'handoff_max_preserved_integer_fcurve_delta':err,'held_cup_actor_basis_error':float(hold_error),'source_strips':[{'name':x.name,'start':x.frame_final_start,'end_exclusive':x.frame_final_end},{'name':y.name,'start':y.frame_final_start,'end_exclusive':y.frame_final_end}],'audio':[snd.frame_final_start,snd.frame_final_end],'source_audio_sha256':master['canonical_audio_sha256'],'shared_shrine_objects':len(shrine_objs),'defects':['B3 pickup ellipse/pose match needs review','B2 elder physically holding thread ends not yet approved','Provisional viseme alignment']},indent=2))
print('NATIVE_MASTER_SAVED',flush=True)
