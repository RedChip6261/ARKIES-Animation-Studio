#!/usr/bin/env python3
"""Fail closed preflight / postflight for actual storyboards. Does not render images.
Approval receipts must reference explicit user approval; this script cannot supply consent.
A future actual renderer should invoke preflight BEFORE generating any pictures, then postflight.
"""
import argparse, hashlib, json, pathlib, re, struct
DIGEST=re.compile(r"^[a-f0-9]{64}$")
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def preflight(manifest,required,root):
    records=json.loads(manifest.read_text())
    if records.get("schema")!=1: raise ValueError("Wrong design approval schema")
    if records.get("status")!="USER_APPROVED_FOR_STORYBOARD": raise ValueError("Character sheets not approved by user")
    if not records.get("user_approval_receipt"): raise ValueError("Missing explicit user-approval reference")
    locks=records.get("designs",{})
    for char in required:
        d=locks.get(char,{})
        if d.get("status")!="USER_APPROVED_EXACT_SHEET_AND_ASSET": raise ValueError("Unapproved "+char)
        for role in ("sheet","asset"):
            path=root/d[role]["relative_path"]
            digest=d[role]["sha256"]
            if not path.is_file() or not DIGEST.fullmatch(digest) or sha(path)!=digest: raise ValueError(f"{char} {role} hash mismatch")
    return records
def postflight(ep,root,design_approval,required,images):
    lock=preflight(design_approval,required,root)
    lock_hash=sha(design_approval)
    records=json.loads(images.read_text())
    if records.get("episode")!=ep or records.get("fps")!=24 or records.get("frames")!=3600 or records.get("design_approval_manifest_sha256")!=lock_hash: raise ValueError("Timeline/lock mismatch")
    frames=records.get("frame_images",[])
    if len(frames)!=3600: raise ValueError("Need 3600 actual frame images, not keyframe references")
    seen=set(); content_seen={}
    for i,r in enumerate(frames):
        expected=f"boards/{ep}/F{i+1:04}.png"
        if r.get("frame_index")!=i or r.get("relative_path")!=expected or expected in seen: raise ValueError("Missing/duplicate frame path")
        path=root/expected; digest=r.get("sha256","")
        if not path.is_file() or not DIGEST.fullmatch(digest) or sha(path)!=digest: raise ValueError("Missing image or bad hash "+expected)
        if r.get("creation_mode")!="INDIVIDUAL_FRAME_RENDER": raise ValueError("Keyframe pointer or copy is not accepted "+expected)
        raw=path.read_bytes()
        if raw[:8]!=b"\x89PNG\r\n\x1a\n" or raw[12:16]!=b"IHDR": raise ValueError("Not actual PNG "+expected)
        w,h=struct.unpack(">II",raw[16:24])
        if w<=0 or h<=0 or abs(w/h-9/16)>0.02: raise ValueError("Wrong aspect ratio "+expected)
        if digest in content_seen and not r.get("intentional_hold_reason"): raise ValueError("Identical images require explicit legitimate hold explanation "+expected)
        content_seen[digest]=i;seen.add(expected)
    return {"episode":ep,"frames":3600,"unique_png_digests":len(content_seen),"status":"FILE_AND_IDENTITY_STRUCTURE_PASS_ONLY_VISUAL_REVIEW_REQUIRED","visual_approval":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--episode",default="E002");p.add_argument("--root",required=True,type=pathlib.Path);p.add_argument("--approval",required=True,type=pathlib.Path);p.add_argument("--required",nargs="+",required=True);p.add_argument("--images",type=pathlib.Path); a=p.parse_args()
    if a.images: print(json.dumps(postflight(a.episode,a.root,a.approval,a.required,a.images)))
    else:
        preflight(a.approval,a.required,a.root);print("APPROVAL REFERENCES AND EXACT ASSETS CHECKED; continue only under real user authorization")
