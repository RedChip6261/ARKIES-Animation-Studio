#!/usr/bin/env python3
"""Render actual archived source meshes; no new characters or source edits."""
import argparse,json,subprocess,hashlib,pathlib,os,sys,concurrent.futures
from PIL import Image,ImageDraw,ImageFont,ImageOps
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[1]  # production/cpp_cast_lookdev -> repo
MAN=ROOT/"production/krishna_formula_cast/wardrobe_review_v3/manifest.json"
parser=argparse.ArgumentParser()
parser.add_argument("--roles",default="all")
parser.add_argument("--blender",default="blender")
parser.add_argument("--out",default="cpp-cast-review")
parser.add_argument("--workers",type=int,default=2)
args=parser.parse_args()
base=MAN.parent; out=pathlib.Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True)
manifest=json.loads(MAN.read_text())
roles=[r for r in manifest["roles"] if args.roles=="all" or r["role"] in args.roles.split(",")]
if not roles:raise RuntimeError("No matching roles")
renderer=out/"cel_render"
subprocess.run(["g++","-std=c++20","-O3",str(P/"cel_render.cpp"),"-o",str(renderer)],check=True)
def font(size,bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if bold else "")+".ttf"
    return ImageFont.truetype(p,size) if pathlib.Path(p).exists() else ImageFont.load_default()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def render(row):
    role=row["role"];d=out/role;d.mkdir(exist_ok=True);source=base/row["native_file"]
    if sha(source)!=row["native_sha256"]:raise RuntimeError("Bad native hash "+role)
    mesh=d/"actual.bin";meta=d/"actual.json"
    log=subprocess.run([args.blender,"-b",str(source),"-t","1","-P",str(P/"export_mesh.py"),"--",str(mesh),str(d/(role+"_eye_binding_fixed.blend"))],capture_output=True,text=True)
    (d/"blender.log").write_text(log.stdout+"\n"+log.stderr)
    if log.returncode!=0 or not mesh.exists() or not meta.exists():raise RuntimeError("Blender export failed "+role+" "+(log.stdout+log.stderr)[-1000:])
    facts=json.loads(meta.read_text());assert facts["source_sha256"]==row["native_sha256"]
    if facts.get("repaired_material_bindings") and not facts.get("derived_native_sha256"):raise RuntimeError("Derived native repair not saved "+role)
    if facts.get("derived_native_sha256"):
        derived=d/facts["derived_native_file"]
        assert sha(derived)==facts["derived_native_sha256"]
        reopen=d/"reopen.bin"
        probe=subprocess.run([args.blender,"-b",str(derived),"-t","1","-P",str(P/"export_mesh.py"),"--",str(reopen)],capture_output=True,text=True)
        (d/"reopen.log").write_text(probe.stdout+"\n"+probe.stderr)
        assert probe.returncode==0 and reopen.exists() and reopen.with_suffix(".json").exists()
        reread=json.loads(reopen.with_suffix(".json").read_text())
        assert not reread["repaired_material_bindings"] and sha(reopen)==sha(mesh)
        facts["derived_native_reopened_identical_mesh"]=True
        reopen.unlink(); reopen.with_suffix(".json").unlink()
    images=[]; hashes={}
    for key,angle,mode in [("front",0,"full"),("three_quarter",45,"full"),("side",90,"full"),("back",180,"full"),("portrait",15,"portrait")]:
        file=d/(key+".ppm");subprocess.run([str(renderer),str(mesh),str(angle),str(file),mode],check=True)
        im=Image.open(file).convert("RGB"); assert im.size==(420,640)
        pix=hashlib.sha256(im.tobytes()).hexdigest();hashes[key]=pix;img=d/(key+".jpg");im.save(img,quality=94,subsampling=0);file.unlink()
        images.append((key,im))
    assert len(set(hashes.values()))==5,"Repeated images"
    # Actual five camera renders, no generative images/stock substitutes.
    w=5*420;h=760;sheet=Image.new("RGB",(w,h),(28,29,37));draw=ImageDraw.Draw(sheet)
    title=role.replace("_"," ").title()
    draw.text((26,14),title.upper()+"  |  ARKIES ORIGINAL NATIVE SOURCE",font=font(30,True),fill=(250,241,222))
    draw.text((26,56),"Cel look-development candidate   •   Geometry unchanged   •   Not production approved",font=font(19),fill=(230,207,169))
    for i,(label,im) in enumerate(images):
        sheet.paste(im,(i*420,86));draw.text((i*420+12,729),label.replace("_"," ").title(),font=font(20,True),fill=(246,241,232))
    sheet.save(d/(role+"_cpp_sheet.jpg"),quality=92,subsampling=0)
    facts.update({"role":role,"view_pixel_hashes":hashes,"image_count":5,"render_technique":"C++20 actual mesh, three-step cel lighting + shadow visibility, depth ink, 2x AA","design_approval":False})
    meta.write_text(json.dumps(facts,indent=2)); mesh.unlink()
    print("PASS",role,"triangles",facts["triangles"],flush=True)
    return {"role":role,"native_sha256":facts["source_sha256"],"triangles":facts["triangles"],"objects":len(facts["objects"]),"views":hashes,"sheet":str((d/(role+"_cpp_sheet.jpg")).relative_to(out)),"status":"LOOK_REVIEW_ONLY"}
results=[];failed=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
    futures={ex.submit(render,r):r["role"] for r in roles}
    for f in concurrent.futures.as_completed(futures):
        try:results.append(f.result())
        except Exception as e:failed.append({"role":futures[f],"error":str(e)});print("FAIL",futures[f],e,flush=True)
results.sort(key=lambda x:x["role"])
summary={"native_candidates_expected":len(roles),"success":len(results),"failed":failed,"roles":results,"locked_original_krishna_shiva":"unchanged; previously approved original 360 preview; not re-rendered by this pipeline","approval":"not approved; visual look review only; no geometry changes"}
(out/"CPP_Cast_QA.json").write_text(json.dumps(summary,indent=2))
# Compact all-role contact pages to inspect every actual individual render before delivery.
for start in range(0,len(results),6):
    batch=results[start:start+6]
    page=Image.new("RGB",(1800,3*390),(26,27,34));draw=ImageDraw.Draw(page)
    for k,r in enumerate(batch):
        im=Image.open(out/r["sheet"]);im.thumbnail((900,365));x=(k%2)*900;y=(k//2)*390
        page.paste(im,(x,y));draw.text((x+10,y+365),r["role"]+"  |  REVIEW",font=font(19),fill=(240,232,215))
    page.save(out/f"Casting_Look_Review_{start//6+1:02}.jpg",quality=90)
if failed:sys.exit(1)
