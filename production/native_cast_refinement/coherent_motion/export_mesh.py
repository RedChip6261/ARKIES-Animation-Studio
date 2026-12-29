"""Export actual evaluated Blender triangle geometry, with read-only source verification."""
import bpy, sys, json, struct, math, hashlib, pathlib
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
out=pathlib.Path(args[0]); out.parent.mkdir(parents=True,exist_ok=True)
src=pathlib.Path(bpy.data.filepath)
source_hash=hashlib.sha256(src.read_bytes()).hexdigest()
dg=bpy.context.evaluated_depsgraph_get()
scene=bpy.context.scene
def srgb(x):
    x=max(0.,min(1.,float(x)))
    return 12.92*x if x <= .0031308 else 1.055*x**(1/2.4)-.055
def material_color(mat):
    if mat is None:return (.55,.53,.5)
    c=tuple(mat.diffuse_color[:3])
    if mat.use_nodes and mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type=="BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked:
                c=tuple(n.inputs["Base Color"].default_value[:3]); break
            if n.type=="EMISSION" and not n.inputs["Color"].is_linked:
                c=tuple(n.inputs["Color"].default_value[:3]);break
    return tuple(srgb(x) for x in c)
skip=("floor","ground","backdrop","reference plane","render backdrop","shadow plane","stage platform","world plane","guide plane","reference ruler")
bounds=[[float("inf")]*3,[-float("inf")]*3]
objects=[]; triangles=0; points=0; eyes=[]; attribute_corners=0; constant_corners=0; transparent_triangles=0; used_attributes=set(); repaired_material_bindings=[]
with out.open("wb") as f:
    f.write(b"ARC2"+struct.pack("<I",0))
    for obj in sorted(scene.objects,key=lambda x:x.name):
        name=obj.name.lower()
        if obj.type!="MESH" or obj.hide_render or any(s in name for s in skip):continue
        ev=obj.evaluated_get(dg); mesh=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        try:
            mesh.calc_loop_triangles()
            if not mesh.loop_triangles:continue
            world=ev.matrix_world; nm=world.to_3x3().inverted_safe().transposed()
            pos=[world@v.co for v in mesh.vertices]
            if any(not math.isfinite(v) for p in pos for v in p):raise ValueError(obj.name+" nonfinite")
            color=[material_color(m) for m in mesh.materials] or [(.55,.53,.5)]
            attrs=[];transparent=[]
            for m in mesh.materials:
                nodes=list(m.node_tree.nodes) if m and m.use_nodes and m.node_tree else []
                named=[getattr(n,"layer_name","") or getattr(n,"attribute_name","") for n in nodes if n.type in ("VERTEX_COLOR","ATTRIBUTE")]
                named=[n for n in named if n]
                attr=next((mesh.color_attributes.get(n) for n in named if mesh.color_attributes.get(n)),None)
                transp=any(n.type=="BSDF_TRANSPARENT" for n in nodes) and not any(n.type in ("BSDF_PRINCIPLED","BSDF_DIFFUSE","EMISSION") for n in nodes)
                if named and attr is None and not transp:
                    # Ten source-fitted eye meshes contain duplicate authored
                    # pigment layers, but their shared material names an absent
                    # legacy spelling. Only repair this exact verified case.
                    a=mesh.color_attributes.get("ARKIESTint")
                    b=mesh.color_attributes.get("ARKIES_sRGB")
                    if (named==["ARKIES_tint"] and "source fitted" in name and "paint" in name
                        and a and b and a.domain==b.domain and len(a.data)==len(b.data)
                        and all(max(abs(x-y) for x,y in zip(v.color,w.color))<1e-7 for v,w in zip(a.data,b.data))):
                        attr=a
                        repaired_material_bindings.append({"object":obj.name,"material":m.name,"missing":named[0],"authored_duplicate":b.name,"used":a.name,"equal_values":len(a.data)})
                    else:raise RuntimeError("Missing linked pigment "+str(named)+" on "+obj.name+"; actual="+str([(x.name,x.domain) for x in mesh.color_attributes]))
                if attr and attr.domain not in ("POINT","CORNER"):raise RuntimeError("Unsupported source color attribute domain "+attr.domain)
                attrs.append(attr);transparent.append(transp)
            if not attrs:attrs=[None];transparent=[False]
            if all(transparent):continue
            attr_names=[a.name if a else None for a in attrs]
            used_attributes.update(n for n in attr_names if n)
            obj_attr_count=0
            obj_const_count=0
            obj_skip_count=0
            used_colors=[]
            metal=[float("metal" in (m.name.lower() if m else "") or "gold" in (m.name.lower() if m else "") or "copper" in (m.name.lower() if m else "")) for m in mesh.materials] or [0.]
            # Skip purely environmental planar meshes based on both their name and extreme size.
            extent=[max(p[i] for p in pos)-min(p[i] for p in pos) for i in range(3)]
            if extent[2]<.004 and max(extent[:2])>3.0:continue
            oid=len(objects)+1
            for p in pos:
                for i in range(3):bounds[0][i]=min(bounds[0][i],p[i]);bounds[1][i]=max(bounds[1][i],p[i])
            if any(x in name for x in ("iris","pupil","eyeball")):
                eyes.append([sum(v[i] for v in pos)/len(pos) for i in range(3)])
            normals=mesh.corner_normals
            for tri in mesh.loop_triangles:
                pol=mesh.polygons[tri.polygon_index]; mi=min(pol.material_index,len(color)-1); c=color[mi]
                if transparent[mi]:
                    transparent_triangles+=1;obj_skip_count+=1;continue
                attr=attrs[mi]
                buf=[]
                for vi,li in zip(tri.vertices,tri.loops):
                    normal=(nm@normals[li].vector).normalized()
                    if normal.length<.0001:normal=(nm@pol.normal).normalized()
                    buf.extend(pos[vi]);buf.extend(normal)
                    if attr is not None:
                        raw=attr.data[vi if attr.domain=="POINT" else li].color
                        vc=tuple(srgb(x) for x in raw[:3])
                        attribute_corners+=1;obj_attr_count+=1
                    else:
                        vc=c
                        constant_corners+=1;obj_const_count+=1
                    buf.extend(vc)
                    if len(used_colors)<24:used_colors.append(list(vc))
                if not all(math.isfinite(x) for x in buf):raise ValueError("bad triangle normal")
                f.write(struct.pack("<28fI",*buf,metal[mi],oid))
                triangles+=1
            points+=len(pos)
            objects.append({"name":obj.name,"vertices":len(pos),"triangles":len(mesh.loop_triangles),"material_attributes":attr_names,"linked_pigment_corners":obj_attr_count,"constant_corners":obj_const_count,"transparent_triangles_skipped":obj_skip_count,"sample_actual_colors":used_colors})
        finally:
            ev.to_mesh_clear()
    f.seek(4);f.write(struct.pack("<I",triangles))
if len(objects)<2 or triangles<1000:raise RuntimeError("insufficient actual mesh")
if hashlib.sha256(src.read_bytes()).hexdigest()!=source_hash:raise RuntimeError("source changed")
center=[(a+b)*.5 for a,b in zip(*bounds)]
# ARKIES Blender human reference models face -Y; record eye positions to permit QC.
report={"source":src.name,"source_sha256":source_hash,"frame":scene.frame_current,"objects":objects,"triangles":triangles,"vertices":points,"bounds":bounds,"eye_centres":eyes,"front_axis":"-Y","source_unchanged":True,"geometry_modified":False,"linked_pigment_corners":attribute_corners,"constant_corners":constant_corners,"transparent_triangles_skipped":transparent_triangles,"source_color_attributes":sorted(used_attributes),"repaired_material_bindings":repaired_material_bindings}
out.with_suffix(".json").write_text(json.dumps(report,indent=2))
print("EXPORTED",src.name,triangles,"triangles",len(objects),"objects",flush=True)

# Optional derived editable .blend: repair the actual missing binding rather
# than editing or overwriting any archived source. Copy the exact original
# color attribute into the missing material layer; retain all original layers.
if repaired_material_bindings and len(args)>1:
    derived=pathlib.Path(args[1])
    derived.parent.mkdir(parents=True,exist_ok=True)
    for fix in repaired_material_bindings:
        obj=bpy.data.objects[fix["object"]]
        original=obj.data.color_attributes[fix["used"]]
        alias=obj.data.color_attributes.get(fix["missing"])
        if alias is None:
            alias=obj.data.color_attributes.new(name=fix["missing"],type=original.data_type,domain=original.domain)
            original=obj.data.color_attributes[fix["used"]]
            for a,b in zip(alias.data,original.data):a.color=b.color
        assert len(alias.data)==len(original.data)
        assert all(max(abs(x-y) for x,y in zip(a.color,b.color))<1e-7 for a,b in zip(alias.data,original.data))
    bpy.ops.wm.save_as_mainfile(filepath=str(derived),copy=True,compress=True)
    assert hashlib.sha256(src.read_bytes()).hexdigest()==source_hash
    report["derived_native_file"]=derived.name
    report["derived_native_sha256"]=hashlib.sha256(derived.read_bytes()).hexdigest()
    out.with_suffix(".json").write_text(json.dumps(report,indent=2))

