import bpy,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene
names=['Guru • connected','Guru • supported native dhoti front fold']
objects=[next(o for o in s.objects if o.name.startswith(x) and not o.hide_render)for x in names]
body,top,belt,lower=[next(o for o in s.objects if k in o.name and not o.hide_render)for k in ['Connected CC0 body','Continuous fitted torso','Woven continuous sash','Native coherent Continuous bifurcating tailored dhoti']]
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();trees=[tree(v,fs)for o in [body,top,belt,lower]for v,fs,e in [geom(o)]];R={}
 for obj in objects:
  v,fs,e=geom(obj);T=tree(v,fs);R[obj.name]=[len(T.overlap(t))for t in trees]+[len(selfpairs(T,[set(x)for x in fs]))]
 rows.append({'frame':f,'contacts':R});print(rows[-1],flush=True)
pathlib.Path(sys.argv[-1]).write_text(json.dumps(rows,indent=2))
