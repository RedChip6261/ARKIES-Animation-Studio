"""Exploratory topological repair on actual closed choli; no approved file edits."""
import bpy,numpy as np,sys,pathlib,json,bmesh
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene;s.frame_set(7);bpy.context.view_layer.update()
get=lambda p:next(o for o in s.objects if o.type=='MESH'and o.name.startswith(p))
o=get('02 •');B,BF,_=geom(get('01 •'));P,PF,_=geom(get('031 •'));bt,pt=tree(B,BF),tree(P,PF)
ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());V,F,E=geom(o);vv=np.load(str(out.parent/'choli_qa_f007.npz'))['upper'];me.vertices.foreach_set('co',vv.ravel());me.update()
rows=[]
for size in [.0012,.0018,.0025,.0032]:
 ob=bpy.data.objects.new('candidate remesh',me.copy());s.collection.objects.link(ob);ob.matrix_world=Matrix.Identity(4)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 ob.data.remesh_voxel_size=size;ob.data.use_remesh_preserve_volume=True;bpy.ops.object.voxel_remesh()
 V2,F2,E2=geom(ob);t=tree(V2,F2)
 row={'voxel_mm':size*1000,'verts':len(V2),'faces':len(F2),'body':len(t.overlap(bt)),'pallu':len(t.overlap(pt)),'self':len(selfpairs(t,[set(x)for x in F2]))}
 print(row,flush=True);rows.append(row);bpy.data.objects.remove(ob,do_unlink=True)
out.write_text(json.dumps(rows,indent=2))
