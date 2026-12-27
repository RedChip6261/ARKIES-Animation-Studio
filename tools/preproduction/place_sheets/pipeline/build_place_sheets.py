#!/usr/bin/env python3
"""Create individual EDITABLE place sheets for every canonical scene.
No characters, no video, no storyboard imagery; all non-native geometry is provisional."""
import argparse, base64, collections, csv, hashlib, html, json, math, pathlib, re, textwrap, xml.etree.ElementTree as ET
from place_layouts import MATERIALS,E,RAW,parse_layout
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gitblob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def esc(x):return html.escape(str(x),quote=True)
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def hexshade(s,f):
    a=[int(s[i:i+2],16) for i in (1,3,5)];return "#"+"".join(f"{min(255,max(0,round(v*f))):02x}" for v in a)
def mat(key): return MATERIALS.get(key,MATERIALS["stone"])[0]
class SVG:
    def __init__(self,title):
        self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1440" height="1060" viewBox="0 0 1440 1060"><title>{esc(title)}</title><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#2f6381"/></marker><marker id="route" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#9b553b"/></marker></defs>']
    def add(self,x):self.a.append(x)
    def r(self,x,y,w,h,fill,stroke="none",sw=1,rad=0,extra=""):self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(.1,w):.2f}" height="{max(.1,h):.2f}" rx="{rad}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def e(self,x,y,rx,ry,fill,stroke="none",sw=1,extra=""):self.add(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{max(.1,rx):.2f}" ry="{max(.1,ry):.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def line(self,x,y,x2,y2,stroke="#4f5c62",sw=1,extra=""):self.add(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def poly(self,points,fill,stroke="none",sw=1,extra=""):self.add(f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in points)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def text(self,x,y,t,size=17,fill="#23333b",weight=400,anchor="start",extra=""):
        self.add(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Noto Sans Telugu,sans-serif" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{esc(t)}</text>')
    def wrapped(self,x,y,t,width,lines=6,size=16,fill="#26343b",weight=400,dy=21):
        w=textwrap.wrap(str(t),width=width,break_long_words=True,break_on_hyphens=True)
        if len(w)>lines:w=w[:lines];w[-1]=w[-1][:max(0,width-2)]+"…"
        for i,line in enumerate(w):self.text(x,y+i*dy,line,size,fill,weight)
        return y+len(w)*dy
    def write(self,p): self.add("</svg>");p.write_text("\n".join(self.a),encoding="utf-8")
# Source terms are merely extracted textual references, not invented approved props.
TERMS=[
("test stone",r"test(?:ing)? stone|measuring stone|testing slab|test slab"),("black wrist thread",r"black (?:wrist )?thread|wrist thread|black knot"),("clay cup",r"clay cup|buttermilk|cup"),("portrait",r"painted portrait|portrait"),("lamp / diya",r"lamp|diya|wick"),("stove / pot",r"stove|pot lid|pot begins|milk vessel"),("steps",r"step(?:s)?|stair(?:s|way)?"),("well",r"\bwell\b"),("water jars",r"water jar|water pot|pitcher|\bjars?\b"),("temple / altar",r"altar|sanctum|shrine"),("pillar",r"pillar|column"),("door / gate",r"\bdoor\b|doorway|\bgate\b|entrance|threshold"),("tree / roots",r"banyan|tamarind|tree|roots"),("pond / water",r"pond|water|canal|reflection|river"),("stone",r"\bstone\b|rock|boulder|slab"),("bench / seat",r"bench|seats?|\bstool\b"),("bed / cot",r"\bbed\b|bedside|cot"),("road / path",r"road|path|lane|trail"),("registration table",r"registration|register|table"),("ledger / pages",r"ledger|bookshelf|shelves|\bbook\b|pages|record"),("race marker",r"finish line|finish|race|track marker"),("archery target",r"archer|archery|target|arrow"),("ring / boundary",r"\bring\b|boundary|arena"),("gong",r"\bgong\b"),("screen / alcove",r"screen|alcove"),("rope / chain",r"rope|chain|shackle"),("caravan",r"caravan|cart"),("shelter / tent",r"shelter|tent|camp"),("fire / ember",r"fire|ember|flame|hearth"),("dune / sand",r"dune|sand"),("prison barrier",r"cell|prison|bars|grille"),("throne",r"throne"),("bridge",r"bridge"),("tower",r"tower"),("ledge",r"ledge|terrace|balcony"),("lotus",r"lotus|petal"),("gate console",r"console"),("energy boundary",r"sphere|domain|energy|light|glow|pulse"),("tear / emotion",r"tear|cry|tears")]
GROUND_TINT={"earth":"#e0c6a1","sand":"#ead4b1","stone":"#bdbab3","grass":"#b6bf9b","dark":"#777485","void":"#777989"}
NATIVE_MAIN={
"E002_S1":[("Courtyard lime wall masonry 0","Lime wall west"),("Courtyard lime wall masonry 1","Lime wall east"),("Continuous veranda masonry base","Veranda base"),("Below veranda lower step","Lower step"),("Visible inner room floor","Interior floor"),("Carved door jamb","Doorway"),("Tulsi pot","Tulsi"),("Water storage pot","Water jar"),("Buttermilk work stool","Work stool"),("Buttermilk cup","Cup empty"),("Pouring pitcher","Pitcher"),("Traditional buttermilk churn","Churn")],
"E002_S2":[("Courtyard lime wall masonry 0","Lime wall west"),("Courtyard lime wall masonry 1","Lime wall east"),("Continuous veranda masonry base","Veranda base"),("Below veranda lower step","Lower step"),("Visible inner room floor","Interior floor"),("Carved door jamb","Doorway"),("Buttermilk work stool","Work stool"),("Buttermilk cup","Filled cup"),("Pouring pitcher","Pitcher"),("Scene2 heirloom portrait stand top","Portrait stand"),("Exact inherited father portrait painting","Portrait"),("Scene2 small clay diya","Diya")],
"E002_S3":[("Courtyard lime wall masonry 0","Lime wall west"),("Courtyard lime wall masonry 1","Lime wall east"),("Continuous veranda masonry base","Veranda base"),("Below veranda lower step","Lower step"),("Visible inner room floor","Interior floor"),("Carved door jamb","Doorway"),("S3 clay stove left wall","Stove left"),("S3 clay stove right wall","Stove right"),("S3 clay stove back wall","Stove back"),("S3 brass milk vessel","Brass pot"),("S3 fitted trembling brass lid","Pot lid"),("Buttermilk cup","Held cup (not fixed)"),("Scene2 small clay diya","Diya"),("Exact inherited father portrait painting","Portrait")]}
def get_time(label):
    if "·" in label:return label.split("·",1)[1].strip()
    return "Not specified in scene label; inherit only after continuity review."
def illum(t):
    x=t.lower()
    if "rain" in x:return "Rain / overcast proposed; wet surfaces and covered path; keep dry shelter."
    if "night" in x or "midnight" in x or "twilight" in x or "dark" in x:return "Low controlled fill with warm practical pools, retain depth/legibility; no fake silhouette clipping."
    if "dawn" in x or "morning" in x:return "Low-angle morning key and cool shadows; weather/season still unspecified."
    if "dusk" in x or "sunset" in x or "evening" in x:return "Warm low-angle key, cooler ambient fill; maintain direction across cuts."
    if "noon" in x or "midday" in x or "afternoon" in x or "day" in x:return "Daylight key, defined contact shadows and soft reflected fill; weather/season unspecified."
    if "continuous" in x or "following" in x or "later" in x:return "Continue preceding approved light/weather state, not an arbitrary reset."
    if "vision" in x or "glow" in x or "luminous" in x:return "Fictional luminous environment; controlled glow with readable silhouettes."
    return "Light direction/time is provisional; preserve adjacent scene continuity once established."
def focus_feature(layout,label,action):
    low=label.lower().split("·")[0]
    pairs=[("portrait",["portrait"]),("diya",["diya","lamp"]),("steps",["step","stairs"]),("stairs",["step","stairs"]),("doorway",["door","threshold"]),("entrance",["entry","door","approach"]),("exit",["exit","entry","threshold"]),("altar",["altar","shrine"]),("pillar",["pillar"]),("bank",["bank","ledge"]),("reflection",["water","pond"]),("pond",["pond","water"]),("ring",["ring"]),("boundary",["boundary","edge"]),("track",["lane","field","finish"]),("line",["line","marker"]),("bench",["bench"]),("shelves",["shelves"]),("shelf",["shelf","shelves"]),("door",["door","threshold"]),("gate",["gate","threshold"]),("ledge",["ledge"]),("shrine",["shrine"]),("prison",["prison","barrier"]),("throne",["throne"]),("petal",["petal"]),("camp",["camp","shelter"]),("center",["central","center","focal"]),("canal",["canal","landing"]),("balcony",["balcony","parapet"]),("observation",["observation"]),("bridge",["bridge"]),("tower",["tower"]),("root",["root","tree"]),("tree",["tree","root"]),("well",["well"]),("stove",["hearth","vessel"]),("kitchen",["hearth","threshold"]),("corner",["recess","wall"])]
    candidates=[]
    for a,keys in pairs:
        if a in low:
            candidates=[f for f in layout["features"] if any(k in f["label"].lower() for k in keys)]
            if candidates: break
    if not candidates:
        # Prefer a central low focal instrument or action floor, not walls.
        candidates=[f for f in layout["features"] if not any(k in f["label"].lower() for k in ["wall","post","pier","parapet"])]; 
    f=candidates[0] if candidates else layout["features"][0]
    return f
def make_records(source,native):
    docs=[]; scene_ct=0;labels=collections.Counter()
    expected_path=source.parent.parent/"tools/preproduction/frame_storyboard/generated/series_manifest.json"
    expected=json.loads(expected_path.read_text());expected_hashes={x["episode"]:x["source_sha256"] for x in expected["episodes"]}
    for fil in sorted(source.glob("episode_*.json")):
        raw=fil.read_bytes();e=json.loads(raw)["episode"];num=e["number"]; eid=f"E{num:03}"
        assert hashlib.sha256(raw).hexdigest()==expected_hashes[eid],eid
        for s in e["scenes"]:
            i=s["scene"];sid=f"{eid}_S{i}";label=s["location"];labels[label]+=1;scene_ct+=1
            location_family=E[num-1][i-1];layout=parse_layout(location_family)
            action="; ".join(b["action"] for b in s["shots"]);tags=[term for term,pat in TERMS if re.search(pat,action,re.I)]
            focus=focus_feature(layout,label,action)
            doc=dict(place_sheet_id=sid,episode=eid,episode_number=num,episode_title=e["title"],episode_title_te=e["title_te"],scene=i,canonical_location=label,
                canonical_previous_location=e["scenes"][i-2]["location"] if i>1 else None,canonical_next_location=e["scenes"][i]["location"] if i<len(e["scenes"]) else None,
                canonical_episode_opening_location=e["scenes"][0]["location"],canonical_source_sha256=hashlib.sha256(raw).hexdigest(),canonical_source_blob_sha1=gitblob(raw),
                start_frame_24=(4*s["start_frame"]+2)//5,end_frame_24=(4*s["end_frame"]+2)//5,duration_seconds=s["duration_seconds"],
                canonical_action_beats=[dict(id=b["id"],action=b["action"],camera=b["camera"],beat=b["beat"]) for b in s["shots"]],
                canonical_landmark_and_prop_mentions=tags,canonical_time_variant=get_time(label),canonical_audio_palette=s.get("audio_palette"),
                layout_family=location_family,physical_set_identity_status="UNRESOLVED_CANONICAL_OCCURRENCE_NO_AUTOMATIC_MERGE",
                occurrence_identity=sid,scene_place_status="EDITABLE_PLACE_CONCEPT_UNAPPROVED",layout=layout,focus_feature_id=focus["id"],
                scale_status="Relative planning units, not approved map coordinates. Human scale and all paths/prop geometry need actual asset validation.",
                light_proposal=illum(get_time(label)),camera_axis_proposal="Plan C1→C2 on one side of action axis; establish geography, maintain eyelines/screen direction and physical support through cuts.",
                visual_approval=False,storyboard_allowed=False)
            if sid in NATIVE_MAIN:
                ref=json.loads((native/f"{sid}_native_geometry.json").read_text())
                doc.update(scene_place_status="NATIVE_ENVIRONMENT_REFERENCE_EDITABLE_UNAPPROVED",physical_set_identity_status="MEASURED_SHARED_COURTYARD_SHELL_REFERENCE; NOT FULL GEOMETRY OR APPROVAL",
                    native_source=dict(source_file=ref["source_file"],source_sha256=ref["source_sha256"],native_frame=ref["source_native_frame"],unit_system=ref["unit_system"],unit_scale=ref["unit_scale"],
                                       world_geometry_file=f"native/{sid}_native_geometry.json",environment_still=f"native/{sid}_environment.png"),
                    scale_status=f"Native evaluated world coordinates (Blender {ref['unit_system']} scale {ref['unit_scale']}); not surveyed real-world dimensions.")
            docs.append(doc)
    assert scene_ct==324 and len(labels)==275
    return docs,labels
def plan_iso(svg,doc,x,y,w,h):
    lay=doc["layout"];bg=GROUND_TINT.get(lay["ground"],"#d1bf9f")
    # Use family's unique geometric topology, not repeated background recolors.
    svg.r(x,y,w,h,"#ecede5",rad=7)
    evening="night" in doc["canonical_time_variant"].lower() or "dusk" in doc["canonical_time_variant"].lower()
    svg.r(x+5,y+5,w-10,h-10,"#c8d0d2" if not evening else "#8899a8",rad=6)
    ox=x+265;oy=y+100; sx=25;sy=12;sz=41
    def proj(px,py,pz=0):return (ox+(px-py)*sx,oy+(px+py)*sy-pz*sz)
    svg.poly([proj(0,0),proj(12,0),proj(12,8),proj(0,8)],bg,"#34434a",1.5)
    # Fine ground joints rendered only as proposed plan detail.
    for a in range(1,12):
        p,q=proj(a,0,.003),proj(a,8,.003);svg.line(*p,*q,hexshade(bg,.83),.7)
    for b in range(1,8):
        p,q=proj(0,b,.003),proj(12,b,.003);svg.line(*p,*q,hexshade(bg,.83),.7)
    # Back-to-front placement. Floor pads first, then volumetric objects.
    shapes=sorted(lay["features"],key=lambda f:(f["height"]>.1,f["x"]+f["y"]+(f["w"]+f["h"])/3))
    for f in shapes:
        a,b,c,d,z=f["x"],f["y"],f["w"],f["h"],max(0,f["height"])
        color=mat(f["material"]);outline=hexshade(color,.62)
        svg.add(f'<g id="iso_{esc(f["id"])}"><title>{esc(f["label"])} — proposed footprint</title>')
        if f["material"]=="tree":
            p=proj(a+c/2,b+d/2);top=proj(a+c/2,b+d/2,z)
            svg.line(*p,*top,mat("wood"),8);svg.e(top[0],top[1],max(13,c*sx*.6),max(13,d*sy*.8),color,outline,1.2)
            svg.e(top[0]-6,top[1]-5,max(8,c*sx*.38),max(10,d*sy*.53),hexshade(color,1.12),"none")
        elif f["kind"]=="C":
            q=proj(a+c/2,b+d/2,z);r=proj(a+c/2,b+d/2)
            rx=(c+d)*sx*.40;ry=(c+d)*sy*.42
            if z>.025:svg.e(r[0],r[1],rx,ry,hexshade(color,.68),outline,1);svg.r(q[0]-rx,q[1],rx*2,z*sz,hexshade(color,.80));svg.e(q[0],q[1],rx,ry,color,outline,1.0)
            else:svg.e(q[0],q[1],rx,ry,color,outline,1)
        else:
            p0,p1,p2,p3=[proj(px,py,z) for px,py in [(a,b),(a+c,b),(a+c,b+d),(a,b+d)]]
            r0,r1,r2,r3=[proj(px,py,0) for px,py in [(a,b),(a+c,b),(a+c,b+d),(a,b+d)]]
            if z>.02:
                svg.poly([p3,p2,r2,r3],hexshade(color,.76),outline,1)
                svg.poly([p1,p2,r2,r1],hexshade(color,.66),outline,1)
                if f["material"] in ("stone","plaster","brick"):
                    levels=int(z/.42)
                    for lv in range(1,levels+1):
                        if .42*lv<z:
                            p,q=proj(a,b+d,.42*lv),proj(a+c,b+d,.42*lv);svg.line(*p,*q,hexshade(color,.65),.6)
            svg.poly([p0,p1,p2,p3],hexshade(color,1.10),outline,.8)
        # Focal marker on environment, no humans.
        if f["id"]==doc["focus_feature_id"]:
            pt=proj(a+c/2,b+d/2,z+.05);svg.e(pt[0],pt[1],8,5,"#f9f4e8","#a45839",2);svg.text(pt[0],pt[1]-8,"SCENE FOCUS",11,"#653822",700,"middle")
        svg.add("</g>")
    svg.text(x+12,y+h-13,"ISOMETRIC CONCEPT • silhouette, materials and geography for approval",12,"#253740",650)
def plan_top(svg,doc,x,y,w,h):
    svg.r(x,y,w,h,"#f2f0e8",rad=6)
    lay=doc["layout"];features=lay["features"]
    mx=x+28;my=y+20;sc=37
    svg.r(mx,my,12*sc,8*sc,GROUND_TINT[lay["ground"]],"#66757a",1.2,3)
    for n in range(13):svg.line(mx+n*sc,my,mx+n*sc,my+8*sc,"#cfcdc5",.5,extra='stroke-opacity=".7"')
    for n in range(9):svg.line(mx,my+n*sc,mx+12*sc,my+n*sc,"#cfcdc5",.5,extra='stroke-opacity=".7"')
    for f in features:
        X=mx+f["x"]*sc;Y=my+f["y"]*sc;W=f["w"]*sc;H=f["h"]*sc
        col=mat(f["material"]);svg.add(f'<g id="plan_{f["id"]}"><title>{esc(f["label"])}</title>')
        if f["kind"]=="C":svg.e(X+W/2,Y+H/2,W/2,H/2,col,hexshade(col,.60),1.1)
        else:svg.r(X,Y,W,H,col,hexshade(col,.65),1.1,1)
        svg.text(X+W/2,Y+H/2+4,f["id"][1:],12,"#fff" if f["material"] in ("dark","wood","stone","void") else "#24343e",700,"middle")
        svg.add("</g>")
    focus=next(f for f in features if f["id"]==doc["focus_feature_id"])
    cx=mx+(focus["x"]+focus["w"]/2)*sc;cy=my+(focus["y"]+focus["h"]/2)*sc
    svg.e(cx,cy,max(22,focus["w"]*sc/2+.1),max(20,focus["h"]*sc/2+.1),"none","#9b553b",2,extra='stroke-dasharray="7 4"')
    # Camera and motion arrows: conceptual, no authored poses.
    svg.line(mx+20,my+7.35*sc,cx,cy,"#9b553b",2,extra='stroke-dasharray="4 4" marker-end="url(#route)"')
    svg.line(mx+2*sc,my+6.55*sc,cx,cy,"#2f6381",2,extra='marker-end="url(#arrow)"')
    svg.line(mx+9.9*sc,my+6.55*sc,cx,cy,"#2f6381",2,extra='marker-end="url(#arrow)"')
    svg.text(mx+2*sc,my+6.55*sc+18,"C1",14,"#15455f",700,"middle")
    svg.text(mx+9.9*sc,my+6.55*sc+18,"C2",14,"#15455f",700,"middle")
    svg.text(mx+9,my+8*sc+19,"IN / OUT paths proposed · verify on actual assets",12,"#66757a")
    svg.line(mx,my+8*sc+28,mx+sc,my+8*sc+28,"#23333b",3)
    svg.text(mx+sc+7,my+8*sc+32,"1 relative unit (not metre)",12,"#23333b")
    lx=x+494;ly=y+24
    svg.text(lx,ly,"FEATURE KEY",12,"#15455f",700)
    yy=ly+20
    for f in features:
        if yy>y+h-17:break
        svg.r(lx,yy-10,11,11,mat(f["material"]),rad=2)
        lines=textwrap.wrap(f["id"][1:]+" "+f["label"],width=23)[:2]
        for line in lines:svg.text(lx+16,yy,line,11,"#26343b");yy+=14
        yy+=3
    svg.text(x+12,y+h-11,"Orange = action focus / proposed path • blue = planned camera axis",12,"#253740",650)
def native_top(svg,doc,ref,x,y,w,h):
    svg.r(x,y,w,h,"#f4f1e6",rad=6); items={r["name"]:r for r in ref["objects"]}
    m=NATIVE_MAIN[doc["place_sheet_id"]]
    # Overall plan cropped to occupied set shell, measured x/y to scale.
    xmin,xmax,ymin,ymax=-3.1,3.1,-1.35,2.8
    mx=x+16;my=y+20;sc=65.0
    def coord(px,py):return mx+(px-xmin)*sc,my+(ymax-py)*sc
    svg.r(mx,my,(xmax-xmin)*sc,(ymax-ymin)*sc,"#e9deca","#637078",1)
    for k in range(-3,4):
        a,b=coord(k,ymin);c,d=coord(k,ymax);svg.line(a,b,c,d,"#b4b8b7",.7);svg.text(a,b+13,str(k),11,"#56636a",400,"middle")
    for k in range(-1,3):
        a,b=coord(xmin,k);c,d=coord(xmax,k);svg.line(a,b,c,d,"#b4b8b7",.7);svg.text(a-10,b+3,str(k),11,"#56636a",400,"middle")
    # Use actual world-space bounds, including hidden-state flags and moving cup.
    features=[]
    for j,(name,label) in enumerate(m,1):
        o=items.get(name)
        if not o or not o["world_bounds"]:continue
        lo,hi=o["world_bounds"];cx,cy=coord(lo[0],hi[1]);width=max(2,(hi[0]-lo[0])*sc);height=max(2,(hi[1]-lo[1])*sc)
        dyn="Held cup" in label; hidden=o["hidden_render"]
        color="#a9a49c" if ("wall" in label.lower() or "floor" in label.lower()) else "#d4b490" if ("veranda" in label.lower() or "step" in label.lower()) else "#a86c45"
        if "portrait" in label.lower():color="#ab6559"
        if "stove" in label.lower():color="#a55c46"
        if "pot" in label.lower() or "cup" in label.lower() or "diya" in label.lower():color="#ddb25d"
        if "tulsi" in label.lower():color="#799c6c"
        svg.r(cx,cy,width,height,color,"#654e3c",1.3,1,extra='stroke-dasharray="4 3" fill-opacity=".35"' if dyn or hidden else 'fill-opacity=".78"')
        # Label crowded small props via offset callouts, not false transform.
        sx,sy=coord(*o["world_origin"][:2])
        if width<25 or height<20:
            # cluster callouts spaced in a ring around the exact position area
            ang=(j%9)*math.tau/9;tx=sx+25*math.cos(ang);ty=sy+23*math.sin(ang)
            svg.line(sx,sy,tx,ty,"#3e565d",.9);sx,sy=tx,ty
        svg.e(sx,sy,8,8,"#263b48","#fff",1);svg.text(sx,sy+4,str(j),10,"#fff",700,"middle")
        features.append((j,label,o))
    # Native camera location and direction for source active camera, no fresh storyboards.
    active=next((c for c in ref["cameras"] if c["active"]),None)
    if active:
        a=active["world_origin"];f=active["world_forward"];sx,sy=coord(a[0],a[1]);ex,ey=coord(a[0]+f[0]*.65,a[1]+f[1]*.65)
        if mx<=sx<=mx+(xmax-xmin)*sc and my<=sy<=my+(ymax-ymin)*sc:
            svg.line(sx,sy,ex,ey,"#2f6381",2,extra='marker-end="url(#arrow)"');svg.text(sx,sy-7,"SOURCE CAM",10,"#2f6381",700)
    # Orientation arrow + scale.
    svg.line(mx,my+4.15*sc+24,mx+sc,my+4.15*sc+24,"#283a47",3);svg.text(mx+sc+5,my+4.15*sc+28,"1 native unit",12)
    svg.text(mx+300,my+4.15*sc+28,"X →       Y ↑",13,"#283a47",700)
    lx=x+430;yy=y+17;svg.text(lx,yy,"MEASURED CENTRES (X,Y,Z)",11,"#15455f",700);yy+=17
    for j,label,o in features:
        ox,oy,oz=o["world_origin"];suffix=" · HELD" if "Held cup" in label else " · HIDDEN" if o["hidden_render"] else ""
        svg.text(lx,yy,f"{j:02} {label}{suffix}",11,"#24343b",700);yy+=11
        svg.text(lx+14,yy,f"({ox:.3f}, {oy:.3f}, {oz:.3f})",10,"#4d6068");yy+=11
    svg.text(x+10,y+h-10,"Measured world footprints; tight prop cluster callouts offset for legibility.",11,"#333b3f",600)
def build_sheet(doc,native,dest):
    sid=doc["place_sheet_id"];isnative=sid in NATIVE_MAIN;scene=doc["scene"]
    svg=SVG(sid+" — "+doc["canonical_location"]+" — approval required")
    svg.r(0,0,1440,1060,"#faf8f1")
    svg.r(0,0,1440,101,"#19333e")
    svg.text(28,22,"ARKIES STUDIO    /    ADRISHYA AGNI    /    PLACE PREPRODUCTION",13,"#a7c4c8",700)
    title=doc["canonical_location"]
    size=31 if len(title)<50 else 26
    svg.text(28,59,title,size,"#fff",700)
    status="NATIVE SET REFERENCE • NOT APPROVED" if isnative else "EDITABLE PLACE CONCEPT • NOT APPROVED"
    svg.r(1006,15,408,37,"#9c6339",rad=5);svg.text(1210,39,status,14,"#fff",700,"middle")
    svg.text(30,83,f'{sid} · Episode {doc["episode_number"]:03} / {doc["episode_title"]} · Scene {scene} · native frames {doc["start_frame_24"]:04}–{doc["end_frame_24"]-1:04} · 24 fps',14,"#c9dde0")
    svg.text(1006,78,("Measured native world coordinates" if isnative else "Relative concept layout; exact set identity unresolved"),13,"#e7cbb3",600)
    svg.text(24,123,"01    ESTABLISHING VIEW  /  "+("ACTUAL BLENDER SET" if isnative else "EDITABLE 2.5D CONCEPT"),16,"#19333e",700)
    svg.text(740,123,"02    TOP PLAN  /  "+("WORLD X–Y MEASURED" if isnative else "PROPOSED GEOGRAPHY & AXIS"),16,"#19333e",700)
    if isnative:
        png=native/f"{sid}_environment.png";dat=base64.b64encode(png.read_bytes()).decode()
        svg.r(24,136,676,400,"#dce0dc",rad=6)
        svg.add(f'<image x="46" y="143" width="630" height="385" preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{dat}"/>')
        svg.r(35,500,654,28,"#142a35",rad=4,extra='fill-opacity=".88"')
        svg.text(48,519,"Actual existing environment geometry; actors hidden for place inspection, camera diagnostic only.",12,"#fff",600)
        ref=json.loads((native/f"{sid}_native_geometry.json").read_text());native_top(svg,doc,ref,740,136,676,400)
    else:
        plan_iso(svg,doc,24,136,676,400);plan_top(svg,doc,740,136,676,400)
    # Textual scene cards. No fabricated canonical text; full untruncated source in adjacent JSON.
    for x in (24,502,980):svg.r(x,560,436,428,"#eeeee6","#c7d0d0",1,7)
    svg.text(39,585,"03    CANONICAL STORY ROLE",16,"#19333e",700)
    y=610
    for j,b in enumerate(doc["canonical_action_beats"],1):
        svg.text(39,y,f"{j}. {b['id']}",13,"#9b553b",700);y+=19
        y=svg.wrapped(39,y,b["action"],51,4,14,"#293941",400,19);y+=11
    svg.text(39,968,"Exact full scene action included in metadata JSON.",11,"#5d6c70")
    svg.text(517,585,"04    LANDMARKS, PROPS & MATERIALS",16,"#19333e",700)
    svg.text(517,612,"Mentioned in source action (not guessed):",13,"#496b78",700)
    tags=doc["canonical_landmark_and_prop_mentions"] or ["No fixed prop explicitly identified; review full scene."]
    yy=svg.wrapped(517,635," • ".join(tags),51,4,14,"#26343b",400,20)
    svg.text(517,yy+10,"Place continuity:",13,"#496b78",700);yy+=32
    if isnative:
        text={
        "E002_S1":"Brick step seating; cup empty on work stool at native f10; pitcher and churn separate. No placement change proposed. Keep house threshold, veranda and pots anchored.",
        "E002_S2":"Cup full on original stool at native f1; portrait/diya on adjacent native stand. Portrait/lamp partially obscured by actual vessel/churn placement in still; portrait hand visual unapproved; later transfer is no-sip. Preserve exact doorway/step axes.",
        "E002_S3":"Stove + brass pot/lid are native candidate fixed positions. Cup is held at (-.145,-.315,.840) at opening, deliberately hidden in environment-only image. Stool/pitcher hidden by this source; do not silently merge states."
        }[sid]
    else:
        text="All diagram landmarks are relative concept positions; no fixed 3D coordinates or object identities approved. Separate moving/carried props from fixed architecture. "+f"Focus: {next(f['label'] for f in doc['layout']['features'] if f['id']==doc['focus_feature_id'])}."
    yy=svg.wrapped(517,yy,text,50,6,14,"#293941",400,19)
    svg.text(517,yy+8,"Material / style basis:",13,"#496b78",700);yy+=27
    mats=list(dict.fromkeys([doc["layout"]["ground"]]+[f["material"] for f in doc["layout"]["features"]]))
    for m in mats[:5]:
        svg.r(519,yy-12,16,13,mat(m),rad=2);svg.text(540,yy,MATERIALS[m][1],12,"#293941");yy+=18
    svg.text(517,968,("Source geometry/material data recorded; 12-sample still only." if isnative else "Proposed regional materials, original stylized look; not historical proof."),11,"#5d6c70")
    svg.text(995,585,"05    LIGHT, AXIS & APPROVAL GATE",16,"#19333e",700)
    yy=610;svg.text(995,yy,"Time / atmosphere in canonical label:",13,"#496b78",700);yy+=20
    yy=svg.wrapped(995,yy,doc["canonical_time_variant"],50,2,14,"#293941",400,20);yy+=8
    yy=svg.wrapped(995,yy,doc["light_proposal"],50,4,14,"#293941",400,19);yy+=7
    svg.text(995,yy,"Scene geography:",13,"#496b78",700);yy+=20
    related="Prior: "+str(doc["canonical_previous_location"] or "episode opens here")+" • Next: "+str(doc["canonical_next_location"] or "episode ends here")
    yy=svg.wrapped(995,yy,related,50,3,14,"#293941",400,19);yy+=8
    yy=svg.wrapped(995,yy,doc["camera_axis_proposal"],50,4,14,"#293941",400,19);yy+=8
    svg.text(995,yy,"GATE: PLACE SHEET + CHARACTER SHEET",13,"#9b553b",700);yy+=20
    svg.wrapped(995,yy,"Await explicit design/geometry approval; no storyboard pictures or animation. Verify scale, prop support, contact, light, lens and shot continuity.",50,4,13,"#9b553b",500,18)
    svg.text(995,968,("Source remains candidate; do not claim full scene QA." if isnative else "Concept relative units. No alternate angle is canon yet."),11,"#5d6c70")
    svg.r(0,1014,1440,46,"#19333e")
    svg.text(24,1038,f"{sid}  •  {status}  •  Source script SHA256 {doc['canonical_source_sha256'][:16]}…",12,"#dae4e4",650)
    svg.text(1410,1038,"PLACE SHEET  •  NO STORYBOARD IMAGES",12,"#dae4e4",650,"end")
    svg.write(dest)
def main(src,native,out):
    out.mkdir(exist_ok=True,parents=True)
    sheets=out/"sheets";sheets.mkdir(exist_ok=True)
    meta=out/"metadata";meta.mkdir(exist_ok=True)
    docs,labels=make_records(src,native)
    index=[];families=collections.Counter();native_count=0
    for doc in docs:
        sid=doc["place_sheet_id"];svg=sheets/f"{sid}_Place.svg";js=meta/f"{sid}_Place.json"
        build_sheet(doc,native,svg);dump(js,doc)
        # XML structure and explicit no-storyboard gate.
        xml=ET.parse(svg);root=xml.getroot();assert root.attrib["viewBox"]=="0 0 1440 1060"
        assert doc["visual_approval"] is False and doc["storyboard_allowed"] is False
        if sid in NATIVE_MAIN:native_count+=1
        families[doc["layout_family"]]+=1
        index.append(dict(id=sid,episode=doc["episode"],scene=doc["scene"],location=doc["canonical_location"],status=doc["scene_place_status"],
                  layout_family=doc["layout_family"],occurrence_identity=doc["occurrence_identity"],physical_set_identity_status=doc["physical_set_identity_status"],
                  sheet=str(svg.relative_to(out)),sheet_sha256=sha(svg),metadata=str(js.relative_to(out)),metadata_sha256=sha(js),approved=False))
    # Distinct scene sheets do not imply distinct physical sets.
    manifest=dict(schema=1,source_script_commit="152ed8408fd235fcd5772a54365303b68008b130",parent_preproduction_commit="bf17e2ca77cb6e0fe83369565563dc64387890cc",
        counts=dict(canonical_episodes=108,canonical_scene_occurrences=len(index),unique_literal_location_labels=len(labels),layout_typologies_used=len(families),actual_native_environment_reference_sheets=native_count,editable_concept_sheets=len(index)-native_count,approved_place_sheets=0,actual_storyboard_images=0,animation_rendered=0),
        physical_identity_note="Generic labels may represent different physical places; each canonical scene occurrence preserved individually, layout family reused only as a concept. No unverified physical-set mergers. Named place/time relations require approval; E002 recovered identical shared courtyard shell native references only.",layout_family_counts=families,literal_location_label_counts=labels,
        scenes=index)
    dump(out/"Place_Sheet_Index.json",manifest)
    with (out/"Place_Sheet_Index.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(index[0]));w.writeheader();w.writerows(index)
    assert len({e["id"] for e in index})==324 and len({e["sheet_sha256"] for e in index})==324 and native_count==3
    # Compare shared native set shell and critical dynamic prop states without claiming full geometry validation.
    natives={sid:json.loads((native/f"{sid}_native_geometry.json").read_text()) for sid in NATIVE_MAIN}
    objmaps={sid:{o["name"]:o for o in r["objects"]} for sid,r in natives.items()}
    shell_names=["Continuous veranda masonry base","Below veranda lower step","Courtyard lime wall masonry 0","Courtyard lime wall masonry 1","Courtyard lime wall masonry 2","Courtyard lime wall masonry 3","Visible inner room floor","Carved door jamb","Carved door jamb.001","Timber post","Timber post.001","Recess shutter","Recess shutter.001","Recess shutter.002","Tulsi pot","Water storage pot"]
    matches=[]
    for n in shell_names:
        a=[objmaps[sid].get(n) for sid in NATIVE_MAIN]
        if all(a):matches.append(dict(name=n,world_bounds_equal_all_three=all(o["world_bounds"]==a[0]["world_bounds"] for o in a),world_origin_equal_all_three=all(o["world_origin"]==a[0]["world_origin"] for o in a)))
    states={sid:{n:dict(origin=o["world_origin"],hidden=o["hidden_render"],parent=o["parent"]) for n,o in objmaps[sid].items() if n in ("Buttermilk cup","Buttermilk inside cup","Pouring pitcher","Buttermilk work stool","Scene2 heirloom portrait stand top","Scene2 small clay diya","S3 brass milk vessel","S3 fitted trembling brass lid")} for sid in NATIVE_MAIN}
    dump(out/"E002_Native_Place_Continuity.json",dict(scope="exact source object transforms at sampled native frames; original source not changed; no full collision/acting approval",source_sha256={sid:r["source_sha256"] for sid,r in natives.items()},shell_sample_matches=matches,prop_states=states,
        note="S1 empty cup on work stool; S2 filled cup on same coordinates; S3 cup parented to Krishna; placed environment-only objects retained except held cup intentionally hidden from reference still. Source shows S2 portrait/lamp crowded by vessel/churn placement, S3 stool/pitcher hidden and pot close-up needs filmic blocking correction. This checkpoint is not a full native set approval."))
    print(json.dumps(manifest["counts"]))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=pathlib.Path,required=True);p.add_argument("--native",type=pathlib.Path,required=True);p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args();main(a.source,a.native,a.out)
