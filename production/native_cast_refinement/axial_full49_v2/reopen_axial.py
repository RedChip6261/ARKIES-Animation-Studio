import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];root=pathlib.Path(a[0]);out=pathlib.Path(a[1]);role=a[2];s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role') and not o.hide_render};assert 'lower'in objs
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);data={k:geom(o)for k,o in objs.items()};ts={k:tree(v,F)for k,(v,F,e)in data.items()}
 contacts={};errors={}
 for k,(v,F,e) in data.items():
  contacts[k+'/body']=len(ts[k].overlap(bt));contacts[k+'/self']=len(selfpairs(ts[k],[set(x)for x in F]))
  if k!='lower':contacts[k+'/lower']=len(ts[k].overlap(ts['lower']))
  if role=='king':q=np.load(root/(f'hull_qa_f{f:03}.npz' if k=='lower' else f'sash_f{f:03}.npz'))['lower' if k=='lower' else 'sash']
  else:q=np.load(root/f'overlay_qa_f{f:03}.npz')[k]
  errors[k]=float(np.linalg.norm(v-q,axis=1).max()*1000)
 for i,k in enumerate(objs):
  if k=='lower':continue
  for l in list(objs)[i+1:]:
   if l!='lower':contacts[k+'/'+l]=len(ts[k].overlap(ts[l]))
 r={'frame':f,'contacts':contacts,'exact_reopen_error_mm':errors};rows.append(r);print(r,flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'actual reopened native garment lower, outer, body and self; not artistic approval'},indent=2))
