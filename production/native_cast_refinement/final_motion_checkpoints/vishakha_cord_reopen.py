import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());parts={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role')and not o.hide_render};bl=next(o for o in parts.values()if 'choli/tunic'in o.name.lower());pend=next(o for o in s.objects if 'antidote pendant'in o.name.lower());old=s.objects.get('Vishakha • antidote cord');old.hide_viewport=False;rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);D={k:geom(o)for k,o in parts.items()};T={k:tree(v,F)for k,(v,F,e)in D.items()};p={}
 for i,(k,(V,F,E))in enumerate(D.items()):
  p[k+'/body']=len(T[k].overlap(bt));p[k+'/self']=len(selfpairs(T[k],[set(x)for x in F]))
  for l in list(D)[:i]:p[k+'/'+l]=len(T[k].overlap(T[l]))
 V,F,E=geom(old);C0=V.reshape(170,10,3).mean(1);C1=D['cord'][0].reshape(170,10,3).mean(1);P,PF,_=geom(pend);pt=tree(P,PF);anchor=int(np.argmin([pt.find_nearest(Vector(c))[3]for c in C0]));mask=np.array([min((i-anchor)%170,(anchor-i)%170)>7 for i in range(170)]);TS=[bt,tree(*geom(bl)[:2])];dist=lambda C:np.array([min(t.find_nearest(Vector(c))[3]for t in TS)*1000 for c in C[mask]])
 row={'frame':f,'contacts':p,'shoulder_cord_gap_median_before_mm':float(np.median(dist(C0))),'shoulder_cord_gap_median_after_mm':float(np.median(dist(C1))),'shoulder_cord_max_before_mm':float(np.max(dist(C0))),'shoulder_cord_max_after_mm':float(np.max(dist(C1))),'pendant_anchor_delta_mm':float(np.linalg.norm(C1[anchor]-C0[anchor])*1000)};rows.append(row);print(row,flush=True)
pathlib.Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps({'frames':rows,'scope':'actual independent core and cord checks; pendant anchor retained'},indent=2))
