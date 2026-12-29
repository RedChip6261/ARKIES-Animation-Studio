import bpy,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:]
body=next(o for o in s.objects if o.type=='MESH' and ('connected cc0 body'in o.name.lower()or ('integrated'in o.name.lower()and'body'in o.name.lower())))
roles={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role') in ('layer_0','layer_1','hem')}
assert 'layer_0' in roles
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update()
 B,BF,_=geom(body);bt=tree(B,BF)
 ds={k:geom(o) for k,o in roles.items()};T={k:tree(v,fs) for k,(v,fs,e) in ds.items()}
 p={}
 for k,(v,fs,e) in ds.items():
  p[k+'/body']=len(T[k].overlap(bt));p[k+'/self']=len(selfpairs(T[k],[set(x)for x in fs]))
 for k in ('layer_1','hem'):
  if k in T:p['layer_0/'+k]=len(T['layer_0'].overlap(T[k]))
 rows.append({'frame':f,'contacts':p})
print('REOPEN',len([r for r in rows if not any(r['contacts'].values())]),flush=True)
out={'native_sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'roles':{k:o.name for k,o in roles.items()},'frames':rows,'scope':'native cached lower, tunic and hem where present; intentional sewn tunic/hem excluded'}
pathlib.Path(a[0]).write_text(json.dumps(out,indent=2))
