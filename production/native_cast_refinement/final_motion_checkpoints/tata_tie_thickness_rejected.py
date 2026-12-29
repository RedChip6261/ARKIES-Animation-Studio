import bpy,sys,pathlib,numpy as np,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);out=pathlib.Path(a[1]);s=bpy.context.scene;tie=next(o for o in s.objects if o.get('coherent_role')=='tie');m=tie.modifiers.new('Actual woven strap thickness','SOLIDIFY');m.thickness=.0024;m.offset=0;m.use_even_offset=True
# The thin original source is preserved hidden. A physical thickness is evaluated from the corrected native surface.
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;tie=next(o for o in s.objects if o.get('coherent_role')=='tie');lower=next(o for o in s.objects if o.get('coherent_role')=='lower');body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(tie);B,BF,_=geom(body);L,LF,_=geom(lower);T=tree(V,F);p={'body':len(T.overlap(tree(B,BF))),'lower':len(T.overlap(tree(L,LF))),'self':len(selfpairs(T,[set(x)for x in F]))};rows.append({'frame':f,'contacts':p});print(rows[-1],flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'physical solidified strap trial; intended seams excluded'},indent=2))
