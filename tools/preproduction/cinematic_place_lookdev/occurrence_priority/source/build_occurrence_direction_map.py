"""Exact canonical 324 occurrence IDs, original layout still references, family candidates, and scene-specific direction deltas."""
from pathlib import Path
import json,hashlib,csv,zipfile,re
B=Path(__file__).resolve().parents[2];M=B.parent/'places_recovery/generated/metadata';OUT=B/'occurrence_priority';Q=B/'qa/cinematic_family_qa.json';meta={};family={}
for p in M.glob('*_Place.json'):
 d=json.loads(p.read_text());meta[d['place_sheet_id']]=(d,hashlib.sha256(p.read_bytes()).hexdigest())
for q in json.loads(Q.read_text())['families']:family[q['family']]=q
assert len(meta)==324 and len(family)==70
catalog=B.parent/'places_render_catalog/delivery/originals'
if not catalog.is_dir():catalog=B.parent/'place_render_catalog/delivery/originals'
prior={}
for pack in json.loads((catalog/'ORIGINALS_SHA256.json').read_text()):
 p=catalog/pack['name'];assert hashlib.sha256(p.read_bytes()).hexdigest()==pack['sha256']
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for member in z.namelist():
   k=Path(member).stem
   if not re.fullmatch(r'E[0-9]{3}_S[1-3]',k):continue
   assert k not in prior
   prior[k]={'archive':pack['name'],'archive_sha256':pack['sha256'],'member':member,'png_sha256':hashlib.sha256(z.read(member)).hexdigest()}
assert set(prior)==set(meta)
priority=['E001_S1','E001_S2','E001_S3','E003_S1','E003_S2','E003_S3','E004_S1','E004_S2','E004_S3','E005_S1']
rows=[]
def stable(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
for k,(d,sha) in sorted(meta.items()):
 native=bool(d.get('native_source'));rep=k if native else family[d['layout_family']]['source_occurrence'];r=meta[rep][0] if rep in meta else d
 props=d.get('canonical_landmark_and_prop_mentions',[]);rprops=r.get('canonical_landmark_and_prop_mentions',[])
 time=d['canonical_time_variant'];beats=d['canonical_action_beats'];focus=next((f for f in d['layout']['features'] if f['id']==d['focus_feature_id']),None)
 rfeatures={f['id']:f for f in r['layout']['features']};features=d['layout']['features'];feature_changes=[f['id'] for f in features if rfeatures.get(f['id'])!=f]
 removed=[f for f in rfeatures if f not in {g['id'] for g in features}]
 candidate=OUT/'renders'/k
 qpath=candidate/'QA.json';png=candidate/'Hero.png';q=json.loads(qpath.read_text()) if qpath.exists() else None
 approved=False;has_actual=bool(q and png.exists() and q.get('actual_render_sha256')==hashlib.sha256(png.read_bytes()).hexdigest() and q.get('source_sha256')==sha)
 rows.append({'occurrence_id':k,'episode':d['episode'],'scene':d['scene'],'canonical_location':d['canonical_location'],'canonical_previous_location':d.get('canonical_previous_location'),'canonical_next_location':d.get('canonical_next_location'),'start_frame_24':d['start_frame_24'],'end_frame_24':d['end_frame_24'],'canonical_source_sha256':d['canonical_source_sha256'],'exact_place_metadata_sha256':sha,'exact_place_metadata_path':'tools/preproduction/place_sheets/generated/metadata/'+k+'_Place.json','prior_actual_occurrence_still':prior[k],'prior_actual_occurrence_archive_path':'tools/preproduction/place_render_catalog/delivery/originals/'+prior[k]['archive'],'family':d['layout_family'],'family_representative_occurrence':rep,'family_actual_preview_path':'native E002 exact source reference' if native else 'cinematic_place_lookdev/delivery/family_stills/'+d['layout_family']+'.png','physical_identity_status':d['physical_set_identity_status'],'exact_layout_sha256':stable(d['layout']),'layout_matches_representative':stable(d['layout'])==stable(r['layout']),'feature_changes_from_rep':feature_changes,'features_removed_from_rep':removed,'literal_time':time,'time_differs_from_rep':time!=r['canonical_time_variant'],'time_resolution':'UNRESOLVED; scene label lacks time cue, do not inherit without continuity review' if time.startswith('Not specified') else 'Canonical scene label time cue','canonical_action_beats':beats,'canonical_props':props,'additional_props_vs_family_rep':sorted(set(props)-set(rprops)),'props_absent_vs_family_rep':sorted(set(rprops)-set(props)),'canonical_audio_palette':d.get('canonical_audio_palette'),'focus_feature':focus,'light_proposal':d['light_proposal'],'camera_axis_proposal':d['camera_axis_proposal'],'director_constraints':{'focus':focus['label'] if focus else None,'preserve_all_exact_plan_features':True,'reserve_actor_and_prop_routes_from_action_beats':True,'use_canonical_prop_mentions_only_as_scene_requirements_not_fake_assets':True,'scene_specific_camera_beat_ids':[b['id'] for b in beats],'unresolved_set_identity_preserved':True},'priority_occurrence_candidate':has_actual,'priority_actual_png_sha256':q['actual_render_sha256'] if has_actual else None,'priority_candidate_path':'occurrence_priority/delivery/stills/'+k+'.png' if has_actual else None,'visual_approval':approved,'storyboard_allowed':False,'status':'EXACT_NATIVE_E002_ENVIRONMENT_LOOKDEV_REVIEW_ONLY' if native else 'EXACT_OCCURRENCE_CINEMATIC_DRAFT_RENDERED' if has_actual else 'FAMILY_LINKED_OCCURRENCE_STAGING_METADATA_ONLY'})
(OUT/'qa/occurrence_direction_map_324.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
columns=['occurrence_id','canonical_location','family','family_representative_occurrence','layout_matches_representative','literal_time','time_differs_from_rep','additional_props_vs_family_rep','focus_feature','priority_occurrence_candidate','status']
with (OUT/'qa/occurrence_direction_map_324.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=columns);w.writeheader()
 for r in rows:w.writerow({k:json.dumps(r[k],ensure_ascii=False) if isinstance(r[k],(dict,list)) else r[k] for k in columns})
summary={'occurrences':len(rows),'distinct_occurrence_ids':len({r['occurrence_id'] for r in rows}),'families':len(family),'native_exact_occurrences':sum(r['status'].startswith('EXACT_NATIVE') for r in rows),'actual_priority_occurrence_drafts':sum(r['priority_occurrence_candidate'] for r in rows),'matching_layout_template':sum(r['layout_matches_representative'] for r in rows),'time_different_than_family':sum(r['time_differs_from_rep'] for r in rows),'prop_mention_delta_occurrences':sum(bool(r['additional_props_vs_family_rep'] or r['props_absent_vs_family_rep']) for r in rows),'prior_actual_png_archives_verified':18,'prior_actual_png_members_verified':len(prior),'visual_approvals':0,'storyboard_approved':0}
(OUT/'qa/occurrence_direction_map_summary.json').write_text(json.dumps(summary,indent=2));print(summary)
