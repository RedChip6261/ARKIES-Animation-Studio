"""A real, editable 1200-frame native source timeline, not a finished video.
Each authored strip is the actual embedded Blender scene, not a movie/image.
Unproduced intervals are explicit red QC slates. Never export this review master.
"""
import bpy,hashlib,json,os,sys
from pathlib import Path
P=Path(__file__).resolve().parent
A=P.parent
canon=json.loads((A/'benchmark_e002/episode_002_canonical.json').read_text())
openaudit=json.loads((P/'opening_prop_actor_audit.json').read_text())
threadaudit=json.loads((P/'thread_prop_actor_audit.json').read_text())
assert [q['frame'] for q in openaudit]==list(range(1,217)) and all(q['pass']for q in openaudit)
assert [q['frame'] for q in threadaudit]==list(range(25,121)) and all(q['pass']for q in threadaudit)
prop_audit=json.loads((P/'opening_thread_nonprop_preservation.json').read_text())
assert prop_audit['opening']['pass'] and prop_audit['thread']['pass']
master=bpy.context.scene;master.name='E002 • Scene 1 native production master — RED';
for o in list(master.objects):bpy.data.objects.remove(o,do_unlink=True)
master.frame_start=1;master.frame_end=1200;master.render.fps=24;master.render.fps_base=1;master.render.resolution_x=1080;master.render.resolution_y=1920;master.render.resolution_percentage=100;master.render.use_sequencer=True
master.render.filepath='//DO_NOT_EXPORT_RED/'
master['production_gate']='RED / PARTIAL NATIVE SOURCE ONLY. Explicit unfinished intervals and D03 audio missing. No full render permitted.'
master['canonical_screenplay_ref']='152ed8408fd235fcd5772a54365303b68008b130';master['orientation']='9:16';master['continuity']='Krishna sits on step; Ammamma stands; right wrist thread. Native source only, no editorial completion claim.'
se=master.sequence_editor_create();seq=se.sequences
rows=[];sources=[]
def append_scene(path,name,first,last,start,scope):
 h=hashlib.sha256(path.read_bytes()).hexdigest()
 with bpy.data.libraries.load(str(path),link=False) as (data_from,data_to):
  assert len(data_from.scenes)==1,(path,data_from.scenes)
  data_to.scenes=[data_from.scenes[0]]
 sub=data_to.scenes[0];assert sub is not None
 sub.name=name;sub.frame_start=first;sub.frame_end=last;sub.render.fps=24;sub.render.fps_base=1
 sub.render.use_sequencer=False
 # Master carries exact sample-aligned audio; no duplicate source sound strips.
 if sub.sequence_editor:
  for q in list(sub.sequence_editor.sequences):sub.sequence_editor.sequences.remove(q)
 strip=seq.new_scene(name,sub,2,start)
 strip.scene_input='CAMERA'
 assert strip.frame_final_start==start and strip.frame_final_duration==last-first+1,(name,strip.frame_final_start,strip.frame_final_duration)
 strip.blend_type='REPLACE';sub['canonical_scope']=scope;sub['source_sha256']=h
 sources.append({'original_file':path.name,'sha256':h,'scene':name,'source_frames':[first,last],'master_frames':[start,start+last-first],'scope':scope})
 rows.append({'start_frame':start,'end_frame_exclusive':start+last-first+1,'status':'NATIVE_SOURCE_REVIEW_ONLY','name':name,'source_scope':scope})
 print('STRIP',name,first,last,strip.frame_final_start,strip.frame_final_end,flush=True)
 return sub
def gap(name,start,stop,reason):
 c=seq.new_effect('RED • '+name,'COLOR',1,start,frame_end=stop);c.color=(.11,.012,.018)
 t=seq.new_effect('UNPRODUCED • '+name,'TEXT',3,start,frame_end=stop);t.text='UNPRODUCED\n'+name+'\n'+reason;t.font_size=34;t.location=(.5,.52);t.align_x='CENTER';t.color=(1,1,1,1);t.use_shadow=True
 rows.append({'start_frame':start,'end_frame_exclusive':stop,'status':'UNPRODUCED_RED_GAP','name':name,'reason':reason})
# This master is an editable source assembly of the real known native authored segments.
# Optional arrival and placement candidates are added only when separately approved.
gap('Krishna return / step sit',1,37,'Await native rebinding + exact seated contact. No hold/interpolated substitute.')
append_scene(P/'E002_Opening_Prop_Continuity_Candidate.blend','S1 • B1 Concern and reply',1,216,37,'Actual seated-step native opener geometry; exact actor/camera preserved; separated empty cup and pot on stool; source +36 frames aligns D01/D02.')
gap('Work aside / cup pickup',253,414,'Native prop reach, pickup and natural body transition not authored.')
append_scene(P/'E002_Pour_Liquid_Contained_Candidate.blend','S1 • B2 Pour buttermilk',1,96,414,'Corrected cup-local true liquid; independent actor+cloth replay separately documented; user approval pending.')
gap('Set down vessels / offer right wrist',510,565,'Actual placement & release transition unapproved; D03 corrected voice missing.')
threadpath=P/'E002_Thread_Prop_Continuity_Candidate.blend'
if not threadpath.exists():threadpath=A/'motion/organic_contact/E002_Organic_Arm_Contact_Final_Review.blend'
append_scene(threadpath,'S1 • B2 Thread tail adjust',25,120,565,'Actual approved scoped right-wrist grasp/tug/settle/release; not full knot simulation. D04 facial performance absent; exact separated motion only.')
gap('Thread / reaction continuation',661,817,'Complete canonical knot inspection, concerned look and contact continuity.')
gap('B3 Reassurance and seal check',817,1201,'D05/D06 exact audio placed; native wrist turn, Krishna reaches loose end then obeys and Telugu facial acting not yet authored.')
wav=P/'E002_S1_50s_Dialogue_Only_D03_BLOCKED.wav'
sound=seq.new_sound('Exact canonical user PCM (D03 BLOCKED)',str(wav),4,1)
assert sound.frame_final_duration==1200
# Episode markers use half-open frame windows; rounding absolute boundaries avoids drift.
frame=lambda f30:round(f30*24/30)+1
for shot in canon['episode']['scenes'][0]['shots']:
 master.timeline_markers.new(shot['id']+' • '+shot['beat'],frame=frame(shot['start_frame']))
for i,d in enumerate([d for b in canon['episode']['scenes'][0]['shots']for d in b['dialogue']],1):
 name=f'D0{i} '+('BLOCKED RIGHT WRIST AUDIO' if i==3 else 'canonical cue')
 master.timeline_markers.new(name,frame=frame(d['start_frame']))
# Absolute master motion/gap coverage audit.
rows.sort(key=lambda x:x['start_frame'])
assert rows[0]['start_frame']==1 and rows[-1]['end_frame_exclusive']==1201
for a,b in zip(rows,rows[1:]):assert a['end_frame_exclusive']==b['start_frame'],(a,b)
authored=sum(q['end_frame_exclusive']-q['start_frame']for q in rows if q['status']=='NATIVE_SOURCE_REVIEW_ONLY')
manifest={'master_scope':'RED actual native source timeline, not full render or final continuity; gap slates are internal QC only','fps':24,'total_frames':1200,'native_source_frames':authored,'unproduced_frames':1200-authored,'segments':rows,'embedded_source_scenes':sources,'exact_audio_file':wav.name,'audio_sha256':hashlib.sha256(wav.read_bytes()).hexdigest(),'D03':'silence; awaiting corrected right-hand Gemini Kore audio','arrival_review_not_inserted':{'source':'E002_Krishna_Arrival_Step_Sit_V3_REVIEW.blend','Library':'libfile_d00cb8b5590c81919945330149caad9b','reason':'native endpoint matches under .5 micrometers, inherited dhoti self/inter-leg/step contact gate RED; do not mark as approved'},'prop_audit':{'opening_frames':216,'pour_frames':96,'thread_frames':96,'nonprop_preservation':prop_audit},'work_surface':'Two bounded placement/layout probes failed; retain original courtyard stool and exact explicit red gaps.'}
(P/'scene1_source_manifest_v2.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
bpy.context.window.scene=master
# Preserve portable packed PCM inside the master. Embedded native scenes already own their geometry.
bpy.ops.file.pack_all()
master.frame_set(37)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Scene1_Native_Partial_Master_V2_RED.blend'),compress=True)
print('SCENE1_NATIVE_PARTIAL',authored,1200-authored,'frames',flush=True)
