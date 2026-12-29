import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);out=pathlib.Path(a[1]);s=bpy.context.scene
get=lambda k:next(o for o in s.objects if o.type=='MESH'and o.name.startswith(k)and not o.hide_render)
body=get('01 •');upper=next(o for o in s.objects if o.get('coherent_role')=='choli')
lower,hem,pallu,motif=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('lower','hem','pallu','motif')]
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update()
 ds={k:geom(o)for k,o in dict(body=body,upper=upper,pallu=pallu,lower=lower,hem=hem,motif=motif).items()}
 ts={k:tree(v,fs)for k,(v,fs,e)in ds.items()}
 p={x+'/'+y:len(ts[x].overlap(ts[y]))for x,y in [('lower','body'),('lower','upper'),('lower','pallu'),('hem','body'),('pallu','body'),('pallu','upper'),('motif','body'),('upper','body')]}
 for k in ('lower','pallu','upper'):p[k+'/self']=len(selfpairs(ts[k],[set(x)for x in ds[k][1]]))
 err={k:float(np.linalg.norm(ds[k][0]-np.load(folder/(stem+f'_f{f:03}.npz'))[k],axis=1).max()*1000)for k,stem in [('pallu','pallu_full_qa'),('motif','motif_full_qa')]}
 row={'frame':f,'contacts':p,'reopen_error_mm':err};rows.append(row);print(row,flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'reopened full native lower, pallu, motif and upper; artistic approval pending'},indent=2))
