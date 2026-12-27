#!/usr/bin/env python3
"""Rasterize editable SVGs locally through librsvg/cairo, then validate and contact-sheet.
No image generation model; actual source PNGs embedded in native place sheets."""
import argparse,ctypes as C,ctypes.util,hashlib,json,pathlib,collections
from PIL import Image,ImageDraw,ImageFont,ImageStat
def lib(n):return C.CDLL(ctypes.util.find_library(n))
rsvg=lib("rsvg-2");cairo=lib("cairo");gobject=lib("gobject-2.0")
class View(C.Structure):_fields_=[("x",C.c_double),("y",C.c_double),("width",C.c_double),("height",C.c_double)]
rsvg.rsvg_handle_new_from_data.argtypes=[C.c_void_p,C.c_size_t,C.c_void_p];rsvg.rsvg_handle_new_from_data.restype=C.c_void_p
rsvg.rsvg_handle_render_document.argtypes=[C.c_void_p,C.c_void_p,C.POINTER(View),C.c_void_p];rsvg.rsvg_handle_render_document.restype=C.c_int
cairo.cairo_image_surface_create.argtypes=[C.c_int,C.c_int,C.c_int];cairo.cairo_image_surface_create.restype=C.c_void_p
cairo.cairo_create.argtypes=[C.c_void_p];cairo.cairo_create.restype=C.c_void_p
cairo.cairo_surface_write_to_png.argtypes=[C.c_void_p,C.c_char_p];cairo.cairo_surface_write_to_png.restype=C.c_int
cairo.cairo_destroy.argtypes=[C.c_void_p];cairo.cairo_surface_destroy.argtypes=[C.c_void_p];gobject.g_object_unref.argtypes=[C.c_void_p]
def render(src,path,w,h):
    raw=src.read_bytes();buf=C.create_string_buffer(raw)
    handle=rsvg.rsvg_handle_new_from_data(buf,len(raw),None)
    if not handle:raise RuntimeError("SVG load fail "+str(src))
    surface=cairo.cairo_image_surface_create(0,w,h);cr=cairo.cairo_create(surface)
    vp=View(0,0,w,h)
    ok=rsvg.rsvg_handle_render_document(handle,cr,C.byref(vp),None)
    status=cairo.cairo_surface_write_to_png(surface,str(path).encode())
    cairo.cairo_destroy(cr);cairo.cairo_surface_destroy(surface);gobject.g_object_unref(handle)
    if not ok or status:raise RuntimeError(f"Raster fail {src} {ok} {status}")
    with Image.open(path) as im:
        assert im.size==(w,h);rgb=im.convert("RGB");stat=ImageStat.Stat(rgb)
        assert min(stat.stddev)>12,(src,stat.stddev)
        return dict(width=w,height=h,bytes=path.stat().st_size,rgb_stddev=[round(v,2) for v in stat.stddev],sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def contact(paths,out,cols=3,tw=420,th=309):
    rows=(len(paths)+cols-1)//cols
    img=Image.new("RGB",(cols*tw,rows*(th+24)),"#182e38");d=ImageDraw.Draw(img)
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",14)
    for i,(label,path) in enumerate(paths):
        with Image.open(path) as q:
            q=q.convert("RGB");q.thumbnail((tw-8,th-5));xx=(i%cols)*tw+4;yy=(i//cols)*(th+24)+22
            img.paste(q,(xx,yy));d.text((xx,yy-18),label,fill="#ffffff",font=font)
    img.save(out,quality=86,optimize=True)
def main(root,out):
    out.mkdir(parents=True,exist_ok=True)
    thumbs=out/"thumbs";thumbs.mkdir(exist_ok=True);reviews=out/"reviews";reviews.mkdir(exist_ok=True)
    idx=json.loads((root/"Place_Sheet_Index.json").read_text());rendered=[];families={};raster_paths=[]
    for r in idx["scenes"]:
        p=root/r["sheet"];assert hashlib.sha256(p.read_bytes()).hexdigest()==r["sheet_sha256"]
        target=thumbs/f"{r['id']}.png";qa=render(p,target,360,265)
        rendered.append(dict(id=r["id"],location=r["location"],status="SVG_RASTER_PASS_NOT_ART_APPROVAL",**qa));raster_paths.append((r["id"]+" · "+r["layout_family"],target));families.setdefault(r["layout_family"],(r["id"]+" "+r["layout_family"],target))
    assert len(rendered)==324 and len({r["sha256"] for r in rendered})==324
    # Scene occurrence contact sheets: 18 per page, 18 pages. Thumbnail set for every sheet.
    for i in range(0,len(raster_paths),18):
        contact(raster_paths[i:i+18],reviews/f"Place_Contact_{i//18+1:02}.jpg",cols=3,tw=360,th=265)
    # 70 visually distinct family representatives, 14 per page.
    familyrows=list(families.values())
    for i in range(0,len(familyrows),14):contact(familyrows[i:i+14],reviews/f"Layout_Families_{i//14+1:02}.jpg",cols=2,tw=450,th=331)
    selected=["E001_S1","E002_S1","E002_S2","E002_S3","E009_S1","E025_S1","E027_S1","E044_S1","E072_S1","E077_S1","E079_S1","E090_S1","E095_S1","E105_S1"]
    for sid in selected:render(root/"sheets"/f"{sid}_Place.svg",reviews/f"{sid}_full.png",1080,795)
    (out/"Place_Raster_QA.json").write_text(json.dumps(dict(status="324 SVGs rasterized; no blank render/duplicate whole-sheet digest; actual frame/story approval still pending",rendered=rendered,counts=idx["counts"]),ensure_ascii=False,indent=2)+"\n")
    print("Rasterized all",len(rendered),"sheets,",len(families),"layout families,",len(selected),"full reference sheets.")
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--input",required=True,type=pathlib.Path);p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();main(a.input,a.out)
