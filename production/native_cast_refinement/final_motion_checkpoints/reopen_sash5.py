import bpy,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];s=bpy.context.scene
obj={'body':next(o for o in s.objects if o.type=='MESH'and'connected cc0 body'in o.name.lower()),'lower':next(o for o in s.objects if o.get('coherent_role')=='layer_0'),'torso':next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render),'sash':next(o for o in s.objects if o.get('coherent_role')=='waist_sash')}
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();ds={k:geom(o)for k,o in obj.items()};ts={k:tree(v,fs)for k,(v,fs,e)in ds.items()};c={k+'/self':len(selfpairs(ts[k],[set(x)for x in ds[k][1]]))for k in ('lower','torso','sash')};c.update({k+'/body':len(ts[k].overlap(ts['body']))for k in ('lower','torso','sash')});c.update({'sash/lower':len(ts['sash'].overlap(ts['lower'])),'sash/torso':len(ts['sash'].overlap(ts['torso']))});rows.append({'frame':f,'contacts':c});print(f,c,flush=True)
pathlib.Path(a[0]).write_text(json.dumps({'sha':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'frames':rows},indent=2))
