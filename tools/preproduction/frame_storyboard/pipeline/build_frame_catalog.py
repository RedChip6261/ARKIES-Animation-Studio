#!/usr/bin/env python3
"""Build exact frame-indexed planning catalog, NOT storyboard images or animation.
Source timings preserved from immutable 108 canonical scripts. No remote calls."""
import argparse, collections, csv, gzip, hashlib, json, pathlib, sys
from e002_shot_plan import SHOTS

SOURCE_REF="152ed8408fd235fcd5772a54365303b68008b130"
REPORT_SCHEMA=1
FPS=24
FRAMES=3600
# Boundaries are absolute (round nearest) to prevent cumulative retiming drift.
def frame30_to24(n):
    if not isinstance(n,int) or n<0: raise ValueError(n)
    return (4*n+2)//5
def sha256(data): return hashlib.sha256(data).hexdigest()
def gitblob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def compact(x): return json.dumps(x,ensure_ascii=False,separators=(",",":"))
def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def timecode(n):
    m=(1000*n+12)//24
    return f"{m//60000:02}:{m%60000//1000:02}.{m%1000:03}"
def check_interval(seq, end, message):
    cur=0
    for s,e in seq:
        if s!=cur or e<=s: raise ValueError(f"{message} invalid interval {(s,e)} expected start {cur}")
        cur=e
    if cur!=end: raise ValueError(f"{message} ended at {cur}, expected {end}")
def episode_index(src):
    raw=src.read_bytes();d=json.loads(raw);e=d["episode"];num=e["number"];eid=f"E{num:03}"
    assert e["fps"]==30 and e["duration_frames"]==4500 and e["duration_seconds"]==150
    check_interval([(s["start_frame"],s["end_frame"]) for s in e["scenes"]],4500,eid)
    assert len(e["scenes"])==3
    scenes=[]; beats=[]; cues=[]
    for s in e["scenes"]:
        bs=s["shots"]; assert len(bs)==3
        assert bs[0]["start_frame"]==s["start_frame"] and bs[-1]["end_frame"]==s["end_frame"]
        for a,b in zip(bs,bs[1:]): assert a["end_frame"]==b["start_frame"]
        scene=dict(scene=s["scene"],location=s["location"],start_30=s["start_frame"],end_30=s["end_frame"],start_24=frame30_to24(s["start_frame"]),end_24=frame30_to24(s["end_frame"]),audio_palette_source=s.get("audio_palette"))
        scenes.append(scene)
        for b in bs:
            bid=b["id"];cue_ids=[]
            for cue in b.get("dialogue",[]):
                cue_id=f"{eid}_D{len(cues)+1:02}"
                assert b["start_frame"]<=cue["start_frame"]<cue["end_frame"]<=b["end_frame"], (eid,cue_id)
                dc=dict(cue_id=cue_id,beat_id=bid,speaker_te=cue["speaker_te"],source_text_te=cue["text_te"],
                        start_30=cue["start_frame"],end_30=cue["end_frame"],start_24=frame30_to24(cue["start_frame"]),end_24=frame30_to24(cue["end_frame"]),source_start_timecode=cue.get("start_timecode"),source_end_timecode=cue.get("end_timecode"),status="CANONICAL_TIMING_ESTIMATE_NEEDS_AUDIO_QA")
                if eid=="E002" and cue_id.endswith("D03"):
                    dc.update(status="BLOCKED_WRONG_LEFT_WRIST_TAKE_DO_NOT_PLAY",
                              requested_corrected_text_te="కుడి చెయ్యి ఇవ్వు బిడ్డా. ముడి సడలకూడదు.",
                              revision_note="Keep archived source unchanged; latest user continuity keeps black thread on right wrist. Corrected recording not verified.")
                cues.append(dc);cue_ids.append(cue_id)
            title=b.get("onscreen_title")
            if title:
                title=dict(title)
                title.update(start_24=frame30_to24(title["start_frame"]),end_24=frame30_to24(title["end_frame"]))
            beats.append(dict(beat_id=bid,scene=s["scene"],location=s["location"],source_beat=b["beat"],start_30=b["start_frame"],end_30=b["end_frame"],
                      start_24=frame30_to24(b["start_frame"]),end_24=frame30_to24(b["end_frame"]),canonical_action=b["action"],canonical_camera=b["camera"],canonical_audio_notes=b.get("audio"),cue_ids=cue_ids,onscreen_title=title))
    check_interval([(b["start_24"],b["end_24"]) for b in beats],FRAMES,eid+" converted")
    # Some episodes include adjacent dialogue windows; list all active cues without inventing isolation.
    return dict(id=eid,episode_number=num,title=e["title"],title_te=e["title_te"],arc=e.get("arc"),arc_title=e.get("arc_title"),source_file=src.name,source_ref=SOURCE_REF,source_git_blob_sha1=gitblob(raw),source_sha256=sha256(raw),
                source_continuity=e.get("continuity"),frames=FRAMES,fps=FPS,duration_seconds=150,scenes=scenes,beats=beats,dialogue=cues,notes=d.get("notes",[]))
def native_e002_shots(ep):
    ss=[dict(s) for s in SHOTS]
    check_interval([(s["frame_start"],s["frame_end"]) for s in ss],FRAMES,"E002 storyboard")
    bybeat={b["beat_id"]:b for b in ep["beats"]}
    for s in ss:
        b=bybeat[s["beat_id"]]
        assert b["start_24"]<=s["frame_start"]<s["frame_end"]<=b["end_24"],(s["shot_id"],s["beat_id"])
        s.update(location=b["location"],source_action=b["canonical_action"],source_camera=b["canonical_camera"],
                 title="PROPOSED PREVIS BLOCKING; APPROVAL REQUIRED", start_timecode=timecode(s["frame_start"]),end_timecode=timecode(s["frame_end"]),
                 image_status="BLOCKED_PENDING_APPROVED_CHARACTER_SHEETS_AND_STORYBOARD_RENDERER")
    return ss
def frame_rows(ep,shotplans):
    beatn=0;shotn=0; cues=ep["dialogue"]
    for f in range(FRAMES):
        while f>=ep["beats"][beatn]["end_24"]: beatn+=1
        b=ep["beats"][beatn]
        active=[d["cue_id"] for d in cues if d["start_24"]<=f<d["end_24"]]
        title=b["onscreen_title"]
        active_title=title["text"] if title and title["start_24"]<=f<title["end_24"] else None
        base=dict(episode=ep["id"],frame_index=f,frame_number=f+1,pts_numerator=f,pts_denominator=FPS,timecode=timecode(f),
                  canonical_scene=b["scene"],canonical_beat=b["beat_id"],location=b["location"],
                  source_30_sample_num=5*f,source_30_sample_den=4,
                  source_action=b["canonical_action"],source_camera=b["canonical_camera"],source_continuity=ep["source_continuity"],
                  active_dialogue=active,title_overlay=active_title,required_image=f"boards/{ep['id']}/F{f+1:04}.png",
                  actual_image=None,visual_status="BLOCKED_PENDING_APPROVED_CHARACTER_SHEETS",render_allowed=False)
        if shotplans:
            while f>=shotplans[shotn]["frame_end"]: shotn+=1
            s=shotplans[shotn]; den=max(1,s["frame_end"]-s["frame_start"]-1)
            base.update(planned_shot=s["shot_id"],planned_camera=s["camera"],planned_action=s["planned_action"],
                        pose_start=s["pose_start"],pose_end=s["pose_end"],pose_transition_progress_num=f-s["frame_start"],
                        pose_transition_progress_den=den,emotion=s["emotion"],props_state=s["props_state"],
                        continuity_gate=s["continuity_gate"],pose_state="PLANNING_REFERENCE_NOT_ACTUAL_POSE",
                        staging_status="E002_PROPOSED_SHOT_BLOCKING_UNAPPROVED")
        else:
            base.update(planned_shot=None,planned_camera=None,planned_action=None,pose_start=None,pose_end=None,
                        pose_transition_progress_num=None,pose_transition_progress_den=None,emotion=None,props_state=None,
                        continuity_gate="AUTHOR_INTERNAL_SHOTS_AND_POSES_FROM_CANONICAL_BEAT_AND_APPROVED_SHEETS_BEFORE_FRAME_IMAGES",
                        pose_state="UNAUTHORED",staging_status="CANONICAL_BEAT_INDEX_ONLY_INTERNAL_SHOT_BLOCKING_PENDING")
        yield base
def build(source,out):
    out.mkdir(parents=True,exist_ok=True); framesdir=out/"frame_records";framesdir.mkdir(exist_ok=True); metadir=out/"episodes";metadir.mkdir(exist_ok=True)
    inputs=sorted(source.glob("episode_*.json"))
    if len(inputs)!=108: raise ValueError(f"108 canonical episodes required; found {len(inputs)}")
    manifest=[]; total=collections.Counter();e2=None
    for i,p in enumerate(inputs,1):
        ep=episode_index(p)
        assert ep["episode_number"]==i
        plans=native_e002_shots(ep) if i==2 else None
        if plans:
            e2=ep; dump(out/"E002_proposed_shot_plan.json",plans)
        epmeta=metadir/f"{ep['id']}.json";dump(epmeta,ep)
        target=framesdir/f"{ep['id']}_frames.jsonl.gz"
        count=0
        with target.open("wb") as f, gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=9) as gz:
            for rec in frame_rows(ep,plans):
                gz.write((compact(rec)+"\n").encode("utf-8")); count+=1
        assert count==3600
        manifest.append(dict(episode=ep["id"],title=ep["title"],title_te=ep["title_te"],source_file=ep["source_file"],source_git_blob_sha1=ep["source_git_blob_sha1"],source_sha256=ep["source_sha256"],frame_records=count,visual_images=0,scene_count=len(ep["scenes"]),beat_count=len(ep["beats"]),cue_count=len(ep["dialogue"]),planned_shots=len(plans or []),frame_records_path=str(target.relative_to(out)),frame_records_sha256=sha256(target.read_bytes()),metadata_path=str(epmeta.relative_to(out)),metadata_sha256=sha256(epmeta.read_bytes()),status="ACTUAL_FRAME_IMAGES_NOT_GENERATED"))
        total.update(episodes=1,frames=count,scenes=len(ep["scenes"]),canonical_beats=len(ep["beats"]),dialogue_cues=len(ep["dialogue"]),detailed_shot_plans=len(plans or []),actual_storyboard_images=0)
    dump(out/"series_manifest.json",dict(schema=REPORT_SCHEMA,source_ref=SOURCE_REF,output_fps=FPS,timing_rule="nearest absolute 30→24 boundary; t=f/24 seconds; zero-based half-open intervals",counts=total,episodes=manifest,
        caveat="All 388800 entries are frame-indexed planning records, not actual storyboard images. Only E002 has individually authored proposed internal shot blocking; remaining 107 inherit canonical beat action/camera, exact cue timeline, and explicit missing pose/camera plans. No image or animation output generated because approved individual character sheets must precede them."))
    with (out/"series_summary.csv").open("w",encoding="utf-8",newline="") as fp:
        keys=["episode","title","title_te","frame_records","visual_images","scene_count","beat_count","cue_count","planned_shots","status","source_git_blob_sha1","source_sha256","frame_records_sha256"]
        w=csv.DictWriter(fp,fieldnames=keys,extrasaction="ignore");w.writeheader();w.writerows(manifest)
    with (out/"E002_frame_review.csv").open("w",encoding="utf-8",newline="") as fp:
        keys=["frame_index","frame_number","timecode","canonical_scene","canonical_beat","planned_shot","planned_action","planned_camera","pose_start","pose_end","pose_transition_progress_num","pose_transition_progress_den","emotion","props_state","continuity_gate","active_dialogue","title_overlay","required_image","visual_status"]
        w=csv.DictWriter(fp,fieldnames=keys,extrasaction="ignore");w.writeheader()
        for rec in frame_rows(e2,native_e002_shots(e2)):
            rec["active_dialogue"]="|".join(rec["active_dialogue"]);w.writerow(rec)
    print(compact(total))
def verify(source,out):
    m=json.loads((out/"series_manifest.json").read_text())
    assert len(m["episodes"])==108
    total=collections.Counter()
    for x in m["episodes"]:
        original=source/x["source_file"]; ep=episode_index(original)
        assert ep["source_sha256"]==x["source_sha256"] and ep["source_git_blob_sha1"]==x["source_git_blob_sha1"]
        f=out/x["frame_records_path"]
        assert sha256(f.read_bytes())==x["frame_records_sha256"]
        assert sha256((out/x["metadata_path"]).read_bytes())==x["metadata_sha256"]
        plans=native_e002_shots(ep) if ep["id"]=="E002" else None
        n=0
        with gzip.open(f,"rt",encoding="utf-8") as z:
            for line,expected in zip(z,frame_rows(ep,plans),strict=True):
                rec=json.loads(line);assert rec==expected, (ep["id"],n)
                assert rec["actual_image"] is None and rec["render_allowed"] is False
                assert rec["frame_index"]==n and rec["pts_denominator"]==24
                n+=1
        assert n==3600
        total.update(episodes=1,scenes=len(ep["scenes"]),beats=len(ep["beats"]),cues=len(ep["dialogue"]),frames=n,actual_images=0)
    assert total=={"episodes":108,"scenes":324,"beats":972,"cues":1496,"frames":388800,"actual_images":0}, total
    qa=dict(status="PASS_FRAME_PLANNING_ONLY_NOT_VISUAL_APPROVAL",checks=["108 source SHA256 and Git blob identities matched","324 scenes / 972 canonical beats / 1496 canonical dialogue spans","388,800 frame records round-trip equality and complete exact 24fps indexing","E002 detailed proposed shot intervals cover 0–3599 without gaps/overlap within original beat bounds","D03 wrong-left archived content blocked, corrected right-wrist recording unverified","No rendered image or final animation falsely declared"],counts=total)
    dump(out/"verification.json",qa);print(compact(qa))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",required=True,type=pathlib.Path);p.add_argument("--out",required=True,type=pathlib.Path);p.add_argument("--verify-only",action="store_true");a=p.parse_args()
    if not a.verify_only: build(a.source,a.out)
    verify(a.source,a.out)
