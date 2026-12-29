import bpy,sys,pathlib,json,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom
out=pathlib.Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene
o=next(o for o in s.objects if o.type=='MESH'and 'hem woven border'in o.name.lower()and not o.hide_render)
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);np.savez_compressed(out/f'hem_qa_f{f:03}.npz',hem=V.astype('f'))
