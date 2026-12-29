import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and ('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
pants,tunic,hem=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('layer_0','layer_1','hem')]
rows=[]
for fr in range(1,50):
 s.frame_set(fr);bpy.context.view_layer.update();ds={k:geom(o)for k,o in dict(body=body,pants=pants,tunic=tunic,hem=hem).items()};ts={k:tree(v,f)for k,(v,f,e)in ds.items()};p={x+'/'+y:len(ts[x].overlap(ts[y]))for x,y in [('pants','body'),('tunic','body'),('tunic','pants'),('hem','body'),('hem','pants')]};p.update({x+'/self':len(selfpairs(ts[x],[set(y)for y in ds[x][1]]))for x in ('pants','tunic')})
 row={'frame':fr,'contacts':p};rows.append(row);print(row,flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'direct reopened actual baked mesh; lower and hem only'},indent=2))
