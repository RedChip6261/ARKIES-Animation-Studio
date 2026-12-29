import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);out=pathlib.Path(a[1]);role=a[2];s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role') and not o.hide_render};rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);data={k:geom(o)for k,o in objs.items()};ts={k:tree(v,F)for k,(v,F,e)in data.items()};contacts={};errors={}
 for k,(v,F,e) in data.items():
  contacts[k+'/body']=len(ts[k].overlap(bt));contacts[k+'/self']=len(selfpairs(ts[k],[set(x)for x in F]))
  q=np.load(folder/(('hem_qa' if k=='hem' else 'layer_qa')+f'_f{f:03}.npz'))[k];errors[k]=float(np.max(np.linalg.norm(v-q,axis=1))*1000)
 for i,k in enumerate(objs):
  for l in list(objs)[i+1:]:
   if role=='attendant' and set((k,l))=={'layer_1','hem'}:continue # actual hem follows this parent, intentional contact
   contacts[k+'/'+l]=len(ts[k].overlap(ts[l]))
 r={'frame':f,'contacts':contacts,'reopen_delta_mm':errors};rows.append(r);print(r,flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'reopened actual selected multi-layer lower garment scope; other garments/accessories and artistic approval not covered'},indent=2))
