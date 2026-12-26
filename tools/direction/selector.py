#!/usr/bin/env python3
"""ARKIES offline direction selector / auditor. Standard library; no render calls.
Run from anywhere. This program reads assets, emits a plan to stdout, and
fails closed on stale timelines or forbidden effects. It never edits a project.
"""
import argparse
import json
import pathlib
import subprocess
import sys
from collections import Counter
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[2]
CAT = "production/direction/skill_library.json"
EP2 = "production/direction/E002_recipes.json"
EFFECTS = {"volumetric_light", "localized_bloom", "particle_systems", "water_shader"}
def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def read_source(root, path, ref=None):
    if ref:
        return subprocess.check_output(["git","-C",str(root),"show",ref+":"+path], text=True)
    return (root / path).read_text(encoding="utf-8")

def load_json(root, path, ref=None):
    return json.loads(read_source(root,path,ref))

def validate_catalog(lib, root, source_ref=None):
    require(lib["schema"] == "arkies-direction-library-v1", "Unexpected library schema")
    entries = lib["techniques"]
    known = set(entries)
    for ident, e in entries.items():
        require(e["status"] in {"native","native_scoped","native_unapproved","partial","not_needed_e002","not_enabled_native_e002"}, "Invalid capability status: "+ident)
        require(bool(e["gate"] and e["use"]) and 1 <= e["cost"] <= 3, "Invalid capability data: "+ident)
        if e["status"].startswith("native") or e["status"]=="partial":
            require(bool(e["source"]), "Missing code evidence: "+ident)
        for path, needle in e["source"]:
            require(bool(needle) and needle in read_source(root,path,source_ref), "Stale source capability: "+ident+" "+path)
    for group in (lib["scene_profiles"],lib["intent_profiles"]):
        for ident,e in group.items():
            require(set(e["skills"]) <= known, "Unknown technique in "+ident)
    return len(entries)

def choose(lib, scene, intent, extra=(), *, episode=None, shot=None):
    require(scene in lib["scene_profiles"], "Unknown scene profile: "+scene)
    require(intent in lib["intent_profiles"], "Unknown intent: "+intent)
    s,i=lib["scene_profiles"][scene],lib["intent_profiles"][intent]
    wanted=list(dict.fromkeys([*lib["baseline"]["skills"],*s["skills"],*i["skills"],*extra]))
    require(set(wanted) <= set(lib["techniques"]), "Unknown requested skill")
    allowed=set(s["allowedEffects"])
    # Scene fundamentals may include water on a future water location.
    allowed.update(set(s["skills"]) & EFFECTS)
    if episode in lib["episode_constraints"]:
        constraint=lib["episode_constraints"][episode]
        invalid=set(wanted) & set(constraint["forbid"])
        require(not invalid, "Forbidden in "+episode+": "+", ".join(sorted(invalid)))
        allowed &= set(constraint["effects_by_cut"].get(str(shot),[]))
    invalid=(set(wanted)&EFFECTS)-allowed
    require(not invalid, "Effect lacks a scene/shot reason: "+", ".join(sorted(invalid)))
    return {
        "scene_profile":scene,"intent":intent,"lighting":s["light"],"camera_intent":i["camera"],
        "performance_and_composition_check":i["check"],
        "skills":[{"id":k, **lib["techniques"][k]} for k in wanted],
        "not_selected_effects":sorted(EFFECTS-set(wanted)),
        "estimated_complexity_units":sum(lib["techniques"][k]["cost"] for k in wanted),
        "status":"source-level recommendation; actual visual approval pending",
        "always_forbid":lib["always_forbid"],
    }

def make_episode_plan(lib, recipe, project):
    require(recipe["schema"]=="arkies-direction-episode-v1","Unexpected recipe schema")
    e=project["edits"][recipe["episode"]]
    ident=recipe["episode"]
    authored,output=recipe["author_fps"],recipe["output_fps"]
    require((e["fps"],e["frames"])==(authored,recipe["duration_seconds"]*authored),"Stale episode timing")
    factor=Fraction(output,authored)
    # Absolute-clock ceil conversion exactly matches E002 render_episode.sh.
    def ceil_output(n):
        v=n*factor
        return (v.numerator+v.denominator-1)//v.denominator
    shots=e["cuts"]; planned=recipe["shots"]
    require(len(shots)==len(planned)>0,"Incomplete / stale cut list")
    require(set(recipe["scene_profiles"])=={s["id"] for s in e["scenes"]},"Scene list changed")
    voice_count=sum(len(b["dialogue"]) for s in e["scenes"] for b in s["shots"])
    con=lib["episode_constraints"].get(ident,{})
    require(voice_count==con.get("expected_voice_cues",voice_count),"Dialogue count changed")
    rows=[]; previous=0; frame_count=0
    for k,(c,r) in enumerate(zip(shots,planned),1):
        require((k,c["start"],c["end"],c["label"])==(r["shot"],r["start"],r["end"],r["label"]),f"Stale or missing recipe: cut {k}")
        require(c["start"]==previous and c["end"]>previous,f"Timeline gap at cut {k}")
        owner=[s for s in e["scenes"] if s["start"]<=c["start"] and c["end"]<=s["end"]]
        require(len(owner)==1 and owner[0]["id"]==r["scene"],f"Scene boundary changed: {k}")
        beats=[b for b in owner[0]["shots"] if b["start"]<=c["start"] and c["end"]<=b["end"]]
        require(len(beats)==1 and beats[0]["id"]==r["beat"],f"Story beat boundary changed: {k}")
        previous=c["end"]
        start,end=ceil_output(c["start"]),ceil_output(c["end"]); frame_count+=end-start
        selected=choose(lib,recipe["scene_profiles"][r["scene"]],r["intent"],r["extra_skills"],episode=ident,shot=k)
        require(r["emotion"] and r["purpose"],f"Missing story motivation at {k}")
        require(not any(x["status"] in {"not_needed_e002","not_enabled_native_e002"} for x in selected["skills"]),f"Unsupported selected skill in {ident}:{k}")
        # Render source may contain an old WebGL bloom slider; don't claim it
        # is active in the native Blender path. Read the existing camera only.
        row=dict(r,output_start=start,output_end_exclusive=end,output_frame_count=end-start,
            time_s=[round(c["start"]/authored,4),round(c["end"]/authored,4)],
            authored_camera=c["camera"],authored_fx=c.get("fx"),authored_webgl_bloom=c.get("bloom"),
            screenplay_action=beats[0]["action"],location=owner[0]["location"],
            direction=selected,
            future_still_review_frames=sorted({start,(start+end-1)//2,end-1}),
            geometry_lock="Preserve actual actors, props, continuity and original dialogue; not approval to render.")
        rows.append(row)
    require(previous==e["frames"] and frame_count==ceil_output(previous),"Output frame sum invalid")
    require(frame_count==con.get("expected_output_frames",frame_count),"Output frame count changed")
    require(recipe["approval"]["full_render"]=="blocked","This recipe does not authorize a finished render")
    count=Counter(a["id"] for r in rows for a in r["direction"]["skills"])
    return {"episode":ident,"source_checkpoint":recipe["source_checkpoint"],"source":recipe["source"],
      "source_story":recipe["story_source"],"duration_s":recipe["duration_seconds"],"author_fps":authored,
      "fps":output,"frames":frame_count,"cuts":len(rows),"voice_cues":voice_count,
      "approval":recipe["approval"],"budgets":lib["budgets"],"technique_counts":dict(sorted(count.items())),
      "scope":"planning only; no new render or visual approval; source capabilities are not runtime claims","shots":rows}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=pathlib.Path,default=ROOT)
    ap.add_argument("--source-ref",help="Optional local git revision for read-only source evidence and project input")
    ap.add_argument("--shot",type=int,help="Return one actual episode cut after validating all cuts")
    ap.add_argument("--summary",action="store_true",help="Return compact episode QA summary, no per-cut detail")
    ap.add_argument("--scene",help="Reusable scene profile")
    ap.add_argument("--intent",help="Reusable shot intent")
    ap.add_argument("--extra",action="append",default=[],help="Optional explicitly motivated skill; repeat")
    args=ap.parse_args()
    if bool(args.scene) != bool(args.intent):
        ap.error("Both --scene and --intent are required")
    try:
        lib=load_json(args.root,CAT)
        n=validate_catalog(lib,args.root,args.source_ref)
        if args.scene:
            require(not args.shot and not args.summary,"Reusable selection is separate from E002 review")
            result=choose(lib,args.scene,args.intent,args.extra)
        else:
            require(not args.extra,"Use authored episode recipes; no global extra effect")
            recipe=load_json(args.root,EP2)
            project=load_json(args.root,recipe["source"],args.source_ref)
            result=make_episode_plan(lib,recipe,project)
            result["catalog_capabilities_checked"]=n
            if args.shot is not None:
                require(1<=args.shot<=result["cuts"],"Shot number outside episode")
                result=result["shots"][args.shot-1]
            elif args.summary: result.pop("shots")
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError) as exc:
        print("Direction check refused: "+str(exc),file=sys.stderr)
        return 2
    return 0
if __name__=="__main__":
    sys.exit(main())
