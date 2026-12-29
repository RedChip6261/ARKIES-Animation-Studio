import bpy,sys,numpy as np,pathlib,json,hashlib
sys.path.insert(0,sys.argv[-2]);from contact_helpers import geom,tree,selfpairs
out=pathlib.Path(sys.argv[-1]);s=bpy.context.scene
parts={n:next(o for o in s.objects if o.type=='MESH'and not o.hide_render and check(o)) for n,check in {'body':lambda o:'integrated cc0 body'in o.name.lower(),'top':lambda o:'smoothly tailored collar'in o.name.lower(),'trim':lambda o:o.get('coherent_role')=='collar_cuff_trim','belt':lambda o:o.get('coherent_role')=='supported_cloth_belt','edging':lambda o:o.get('coherent_role')=='supported_belt_edging','knot':lambda o:'tied waist sash'in o.name.lower(),'tunic':lambda o:o.get('coherent_role')=='layer_1','pants':lambda o:o.get('coherent_role')=='layer_0','hem':lambda o:o.get('coherent_role')=='hem'}.items()}
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update()
 gs={n:geom(o) for n,o in parts.items()};ts={n:tree(q,fs)for n,(q,fs,e) in gs.items()}
 row={'frame':f}
 for n,others in {'top':['body'],'trim':['body'],'belt':['body','top','tunic','pants'],'edging':['body','top','tunic','pants'],'knot':['body','top','tunic','pants'],'tunic':['body','pants'],'pants':['body'],'hem':['body','pants']}.items():
  row[n]={k:len(ts[n].overlap(ts[k]))for k in others};row[n]['self']=len(selfpairs(ts[n],[set(p)for p in gs[n][1]]))
 rows.append(row)
 print(row,flush=True)
out.write_text(json.dumps({'native_sha':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'frames':rows},indent=2))
