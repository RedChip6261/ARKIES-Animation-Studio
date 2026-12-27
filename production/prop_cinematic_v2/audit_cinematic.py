
import bpy,json,math,hashlib,collections,sys
from pathlib import Path
from mathutils import Vector
P=Path('/workspace/scratch/06e52428a14f/prop_review')
OUT=P/'cinematic_v2'/'all'
FINAL=OUT/'ARKIES_Props_Cinematic_67.blend'
entries=json.loads((P/'inventory.json').read_text()); ids=[e['id'] for e in entries]
def audit_source(path,exp=False):
    bpy.ops.wm.open_mainfile(filepath=str(path));result={}
    for id in ids:
        sc=next((s for s in bpy.data.scenes if s.name.startswith(id+' ·')),None)
        if not sc:continue
        bpy.context.window.scene=sc;bpy.context.view_layer.update();co=bpy.data.collections['PROP_'+id];dg=bpy.context.evaluated_depsgraph_get()
        points=[];parts=[];rows=[];boundaries=0;nonmanifold=0;faces=0;verts=0;zeros=0;bad=0;material_names=set()
        for o in co.objects:
            if o.type not in ('MESH','CURVE'):continue
            ev=o.evaluated_get(dg);m=ev.to_mesh()
            if not m or not len(m.vertices):continue
            m.calc_loop_triangles()
            xyz=[tuple(ev.matrix_world@v.co) for v in m.vertices]
            tr=[tuple(t.vertices) for t in m.loop_triangles]
            points.extend(xyz);verts+=len(xyz);faces+=len(tr)
            zero=sum(t.area<=1e-13 for t in m.loop_triangles);zeros+=zero
            invalid=sum(not all(math.isfinite(v) for v in p) for p in xyz)+sum(any(i<0 or i>=len(xyz) for i in f) for f in tr);bad+=invalid
            edgecount=collections.Counter()
            for f in tr:
                for a,b in zip(f,(f[1],f[2],f[0])):edgecount[tuple(sorted((a,b)))]+=1
            bd=sum(c==1 for c in edgecount.values());nm=sum(c>2 for c in edgecount.values());boundaries+=bd;nonmanifold+=nm
            mat=[a.name if a else 'None' for a in m.materials];material_names.update(mat)
            # Rounded world-coordinate set detects any source coordinate shift; duplicates are not physical geometry changes.
            xyzset=sorted(set(tuple(round(v,7) for v in p) for p in xyz))
            fingerprint=hashlib.sha256(json.dumps(xyzset,separators=(',',':')).encode()).hexdigest()
            parts.append(dict(name=o.name,vertices=len(xyz),triangle_count=len(tr),zero_area=zero,invalid=invalid,open_edges=bd,nonmanifold_edge_overlaps=nm,world_coordinate_set_sha256=fingerprint,materials=mat))
            if exp:
                bb=None
                # use actual world coordinates, normalized for viewer after whole group bounds obtained.
                row=dict(vertices=xyz,indices=tr,colors=[list(a.diffuse_color[:3]) if a else [.5,.47,.42] for a in m.materials] or [[.5,.47,.42]],face_material=[int(t.material_index) for t in m.loop_triangles],name=o.name)
                if id=='P015':
                    color=m.color_attributes.get('Cloth and skin')
                    if color and color.domain=='POINT':row['vertex_colors']=[list(d.color[:3]) for d in color.data]
                if id=='P010' and o.name.startswith('Exact inherited'):
                    # Preserve per-corner texture coordinates. Original UVs and packed image are source assets.
                    vv=[];uv=[];ff=[];mm=[]
                    for t in m.loop_triangles:
                        k=len(vv);ff.append([k,k+1,k+2]);mm.append(int(t.material_index))
                        for loop in t.loops:
                            vv.append(xyz[m.loops[loop].vertex_index])
                            if m.uv_layers.active:uv.append(tuple(m.uv_layers.active.data[loop].uv))
                    row.update(vertices=vv,indices=ff,face_material=mm)
                    if uv:row['uv']=uv;row['texture']='P010_painting.png'
                rows.append(row)
            ev.to_mesh_clear()
        lo=[min(v[i] for v in points) for i in range(3)];hi=[max(v[i] for v in points) for i in range(3)]
        center=[(lo[i]+hi[i])*.5 for i in range(3)];extent=max(hi[i]-lo[i] for i in range(3))
        # source coordinates independent of duplicate pole cleanup and topology representation.
        coords=sorted(set(tuple(round(v,7) for v in p) for p in points));digest=hashlib.sha256(json.dumps(coords,separators=(',',':')).encode()).hexdigest()
        result[id]=dict(id=id,objects=len(parts),vertices=verts,triangles=faces,zero_area_triangles=zeros,invalid_values=bad,open_edges=boundaries,nonmanifold_edges=nonmanifold,bounds=[lo,hi],dimensions=[hi[i]-lo[i] for i in range(3)],world_coordinate_set_sha256=digest,parts=parts,materials=sorted(material_names),camera=bool(sc.camera),render_engine=sc.render.engine)
        if exp:
            for row in rows:row['vertices']=[[round((p[i]-center[i])/extent,7) for i in range(3)] for p in row['vertices']]
            (OUT/'renders'/(id+'.mesh.json')).write_text(json.dumps(rows,separators=(',',':')))
        print('AUDIT',id,verts,faces,zeros,bad,flush=True)
    texture={}
    for im in bpy.data.images:
        if 'father_portrait' in im.name:
            texture[im.name]=dict(size=list(im.size),packed_SHA256=hashlib.sha256(im.packed_file.data).hexdigest() if im.packed_file else None)
    return result,texture
if __name__=='__main__':
    base,bt=audit_source(P/'ARKIES_Props_Independent_Scenes.blend')
    final,ft=audit_source(FINAL,True)
    comparisons=[]
    for id in ids:
        a=base[id];b=final[id];diff=max(abs(a['bounds'][i][j]-b['bounds'][i][j]) for i in range(2) for j in range(3))
        comparisons.append(dict(id=id,kind=next(e['kind'] for e in entries if e['id']==id),native=id<='P015',before=a,after=b,bbox_delta_m=diff,original_coordinate_set_identical=a['world_coordinate_set_sha256']==b['world_coordinate_set_sha256']))
    native=[c for c in comparisons if c['native']]
    for e in native:
        old={p['name']:p['world_coordinate_set_sha256'] for p in e['before']['parts']}
        new={p['name']:p['world_coordinate_set_sha256'] for p in e['after']['parts']}
        e['original_native_part_coordinate_matches']=sum(new.get(n)==h for n,h in old.items())
        e['original_native_part_count']=len(old);e['supplemental_parts']=sorted(set(new)-set(old))
    report=dict(assets=len(comparisons),source_snapshot_native=len(native),native_bbox_max_delta_m=max(c['bbox_delta_m'] for c in native),native_exact_world_coordinate_sets=sum(c['original_coordinate_set_identical'] for c in native),original_father_portrait_image_hash=bt,candidate_father_portrait_image_hash=ft,portrait_exact=bt==ft,totals=dict(triangles=sum(c['after']['triangles'] for c in comparisons),zero_area_before=sum(c['before']['zero_area_triangles'] for c in comparisons),zero_area_after=sum(c['after']['zero_area_triangles'] for c in comparisons),invalid_after=sum(c['after']['invalid_values'] for c in comparisons)),items=comparisons,notes="Topology counts describe evaluated static meshes only; intentionally open fluid surfaces, curtains, thin leaf/cloth, and separate components are not automatically watertight. No production animation fit/rig/collision or artistic approval inferred.")
    (OUT/'full_geometry_audit.json').write_text(json.dumps(report,indent=2))
    print('FINAL AUDIT',{k:v for k,v in report.items() if k!='items'},flush=True)

