import bpy,sys,json,shutil
from pathlib import Path
from mathutils import Vector
P=Path('/workspace/scratch/06e52428a14f/prop_review/cinematic_v2');OUT=P/'all';F=OUT/'ARKIES_Props_Cinematic_67.blend'
sys.path.insert(0,str(P));import prop_lookdev as L
from shadow_studio import attach_shadow
L.OUT=OUT
bpy.ops.wm.open_mainfile(filepath=str(F))
def degenerate(o,extent):
    bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=[ev.matrix_world@x.co for x in m.vertices]
    n=sum(1 for t in m.loop_triangles if ((v[t.vertices[1]]-v[t.vertices[0]]).cross(v[t.vertices[2]]-v[t.vertices[0]])).length_squared < extent**4*1e-18 or t.area<=1e-13)
    ev.to_mesh_clear();return n
report=[]
for id in ('P016','P024','P037'):
    sc=next(s for s in bpy.data.scenes if s.name.startswith(id+' ·'));bpy.context.window.scene=sc;bpy.context.view_layer.update();co=bpy.data.collections['PROP_'+id];lo,hi=L.extent_col(co,sc);extent=max(hi-lo)
    for o in co.objects:
        if o.type!='MESH' or not len(o.modifiers):continue
        for mod in o.modifiers:
            if mod.type!='BEVEL':continue
            old=mod.width;before=degenerate(o,extent)
            if not before:continue
            for factor in [.65,.45,.3,.2,.1,0.]:
                mod.width=old*factor;after=degenerate(o,extent)
                if after==0:break
            report.append(dict(id=id,object=o.name,old_width=old,new_width=mod.width,before=before,after=after))
            print('DEGEN', report[-1],flush=True)
            if after:raise RuntimeError('Unresolved degenerate mesh')
    bpy.context.view_layer.update();lo,hi=L.extent_col(co,sc);d=hi-lo;center=(lo+hi)*.5;extent=max(d)
    attach_shadow(sc,co,id,OUT,center,extent,lo)
    for suffix,rev in [('warm_front3q',False),('warm_reverse3q',True)]:
        L.cam_view(sc,co,id,center,d,extent,rev);sc.render.filepath=str(OUT/'renders'/(id+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
    floor=next(o for o in sc.objects if o.name.startswith('LOOKDEV ground'));floor.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=sc.render.resolution_y=320;sc.render.use_freestyle=False;sd=sc.display.shading;sd.light='STUDIO';sd.color_type='SINGLE';sd.single_color=(.63,.61,.58);sd.show_cavity=True;sd.cavity_type='WORLD';sd.background_type='WORLD';sc.world.color=(.12,.145,.18);L.cam_view(sc,co,id,center,d,extent,False)
    sc.render.filepath=str(OUT/'neutral'/(id+'_neutral_front.png'));bpy.ops.render.render(write_still=True)
    floor.hide_render=False;sc.render.engine='CYCLES';sc.render.resolution_x=sc.render.resolution_y=400;sc.render.use_freestyle=True;L.cam_view(sc,co,id,center,d,extent,False)
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('P001 ·'));bpy.ops.wm.save_as_mainfile(filepath=str(F),compress=True)
(OUT/'degenerate_detail_repair.json').write_text(json.dumps(report,indent=2))
print('DETAIL REPAIR SAVED',flush=True)
