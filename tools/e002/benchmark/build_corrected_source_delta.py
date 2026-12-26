"""Build exact corrected four-source transfer only after scoped geometry gates pass."""
import json, hashlib, zipfile
from pathlib import Path
P=Path(__file__).resolve().parent; S=P.parent/'scene1_production'; M=P.parent/'motion/conversation_native'
deps=json.loads((P/'corrected_source_dependencies.json').read_text())
src={'opening':S/'E002_Opening_Prop_Continuity_Candidate.blend','pour':S/'E002_Pour_Liquid_Contained_Candidate.blend','thread':S/'E002_Thread_Prop_Continuity_Candidate.blend','cup':P/'E002_Cup_Handoff_NoSip_Directed_V2_Candidate.blend'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
for k,p in src.items():assert sha(p)==deps[k]['sha256'] and deps[k]['fps']==24 and not deps[k]['libraries'] and not deps[k]['images'] and not deps[k]['fonts']
def read(p):return json.loads(p.read_text())
def valid(path,count):
 q=read(path);q=q['frames']if isinstance(q,dict)else q
 assert len(q)==count and all(x['pass'] for x in q),(path,len(q));return q
valid(S/'opening_prop_actor_audit.json',216);valid(S/'thread_prop_actor_audit.json',96);valid(S/'pour_liquid_repair_qa.json',96);valid(S/'pour_milk_actor_audit.json',96)
q=read(P/'handoff_all_no_sip_v2_qa.json'); assert len(q)==37 and all(not any(x['over'].values()) and not any(v for b in x['rings'] for k,v in b.items() if k!='gap_mm')for x in q)
q=read(P/'handoff_liquid_plane_all_qa.json');assert len(q)==72 and all(x['world_plane_z_spread_mm']<.01 and x['min_actual_outer_wall_margin_mm']>0 for x in q)
manifest={'title':'ARKIES E002 exact corrected source delta','status':'SCOPED_NATIVE_CANDIDATES_NOT_FINAL','canonical_screenplay_sha256':sha(P/'episode_002_canonical.json'),'sources':deps,
'library_sources':{'opening':'libfile_653da7a5ae088191b8af3e16d835aa98','pour':'libfile_7af5ea2c61208191a7eb630f1ee98797','thread':'libfile_4a841aaeeefc81918a316177dfea1eed','cup':'libfile_fdfe1f0bbf3481918ac23802af85ae9e'},
'scope':{'opening':'216 native frames, canonical opening offset +1.5s; original D01/D02; corrected empty cup and separate supported vessels; all216 prop actor checks pass','pour':'96 native frames, corrected inner cup actual liquid and 9 actor/cloth targets; user visual approval pending','thread':'96 native frames f25-120, frame-by-frame corrected supported vessels and preserved approved hand contact','cup':'f18-89 native72; original handoff f18-52 + newly authored f53-89 no sip; 37 new actual actor/cloth checks, full72 liquid checks; static table prop support not independently certified in this source'},
'remaining':['Source scene transitions and full150s not complete/approved','S1 pour to thread actual placement transition absent','D03 supplied voice wrong left wrist; corrected original-direction voice recording required','Scene2 portrait/cup placement and Scene3 canonical actions not included','No global clipping/garment all-pairs certification or full audio/lip-sync']}
readme="""# E002 Corrected Native Source Delta – scoped not final
This package supersedes the earlier exact source transfer containing invalid overlapping vessels, floating/incorrect milk, and standalone noncanonical sip. It is four actual native Blender source candidates, not a complete episode, and not visual benchmark approval. Preserve original files; create your own review branch; do not overwrite main or existing Freebuff work.
- Opening: f1–216, canonical S1 B1 source offset +1.5s. Actual source camera preserved. Corrected separate supported cup/pot, empty before pour. Exact D01/D02 WAV. Scoped new prop-body/cloth audit all216 pass.
- Pour: f1–96, canonical S1 B2. Corrected actual milk inside true cup lumen and all nine actor/cloth target checks across96. Original rig and stream unchanged. User visual approval pending.
- Thread: f25–120, canonical S1 B2 after pour and placement. Corrected separate supported cup/pot, genuine filled cup. Prior approved hand mechanics unchanged; actual actor/cloth prop checks96/96. Set-down transition not authored here.
- Cup: f18–89, canonical S2 B3, no sip. Exact f18–52 inherited receipt, f53–89 newly authored gentle low hold with correct grip/release. New37 scoped geometry checks and all72 liquid-plane checks. Static background table props not independently certified in this source. User approved prior isolated cup motion, not full new no-sip excerpt.
- Shared source assets: all four native .blend reopened under Blender 4.3.2; all are self-contained, no linked external mesh/images/fonts. Opening audio is external original author path: relink to audio/Conversation_D01_D02_Original_PCM.wav in copy or render frames with sequencer disabled and mux PCM. The exact supplied D01/D02 clips are also included.
- ALL 17 canonical voice clips, cue manifest, timing, SRT available by GitHub ref 9b6f16589b44bd2b5c3985557329d03417f41f69 in RedChip6261/ARKIES-Animation-Studio: audio/voices/E002/clips/E002_D01.wav..E002_D17.wav; E002_cue_manifest.json; verified_timing.json; E002_measured.te.srt. Keep voice IDs. **D03 blocked: original supplied voice says left; approved canonical right wrist continuity needs corrected Kore recording.**
- No music, invented voice, or paid APIs. Use Blender4.3.2 CPU + FFmpeg, preserve immutable checkpoints.
- For review, open actual source in Blender. A low-res render may use included scripts; the pour and thread scripts recreate the representative camera direction while leaving actor source unchanged. Opening script renders affected wide prefix; for a complete native opening use Blender render f1–216 with sequencer disabled. Cup is already directed f18–89 in actual source. Scripts output local frames alongside themselves. Render only scoped previews before user approval. Avoid expensive full 150s render until verified 20-second benchmark accepted by user.
- Verify payload: python verify_source_zip.py <zip>. Manifest verifies every archive entry SHA256/size and CRC. The source package does not include complete missing scenes, production transitions, or user approval.
"""
verify="""import zipfile,hashlib,json,sys
with zipfile.ZipFile(sys.argv[1]) as z:
 assert z.testzip() is None
 m=json.loads(z.read('manifest.sha256.json'))
 assert set(z.namelist())==set(m)|{'manifest.sha256.json'}
 for k,v in m.items():
  b=z.read(k);assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'],k
 print('CRC + exact byte SHA256 verified:',len(m),'entries')
"""
items={f'sources/{p.name}':p for p in src.values()}
items.update({'canonical/episode_002.json':P/'episode_002_canonical.json'})
for n in ['Conversation_D01_D02_Original_PCM.wav','E002_D01.wav','E002_D02.wav']:items[f'audio/{n}']=M/n
for n in ['opening_prop_actor_audit.json','opening_repaired_static_props.json','thread_prop_actor_audit.json','thread_repaired_static_props.json','pour_liquid_repair_qa.json','pour_milk_actor_audit.json','opening_thread_nonprop_preservation.json']:items[f'qa/{n}']=S/n
for n in ['handoff_all_no_sip_v2_qa.json','handoff_liquid_plane_all_qa.json','opening_prefix_geometry.json']:items[f'qa/{n}']=P/n
items['qa/full_excerpt_geometry.json']=M/'garment_constraint_rebuild/full_excerpt_geometry.json'
for n in ['render_corrected_opening_benchmark.py','render_corrected_pour_benchmark.py','render_corrected_thread_benchmark.py']:items[f'scripts/{n}']=P/n
data={k:p.read_bytes()for k,p in items.items()}
data.update({'README.md':readme.encode(),'verify_source_zip.py':verify.encode(),'source_scope.json':json.dumps(manifest,indent=2).encode()})
checks={k:{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}for k,b in data.items()}
out=P/'E002_Corrected_Exact_Native_Source_Delta.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2)as z:
 for k,b in data.items():z.writestr(k,b)
 z.writestr('manifest.sha256.json',json.dumps(checks,indent=2))
with zipfile.ZipFile(out)as z:
 assert z.testzip()is None and all(hashlib.sha256(z.read(k)).hexdigest()==v['sha256'] for k,v in checks.items())
(P/'corrected_source_delta_scope.json').write_text(json.dumps(manifest,indent=2))
(P/'corrected_source_delta_manifest.json').write_text(json.dumps({'archive':out.name,'bytes':out.stat().st_size,'sha256':sha(out),'entry_count':len(checks),'entries':checks},indent=2))
print('VERIFIED SOURCE DELTA',out.stat().st_size,sha(out),len(checks),flush=True)
