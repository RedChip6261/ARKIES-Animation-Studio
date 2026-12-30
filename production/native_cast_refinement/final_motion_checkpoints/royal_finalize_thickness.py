import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;dest=pathlib.Path(sys.argv[-1]);role=sys.argv[-2];o=next(o for o in s.objects if 'native connected shoulder and long mantle'in o.name and not o.hide_render)
m=o.modifiers.new('Physical woven cloth thickness, sewn edges','SOLIDIFY');m.thickness=.00055;m.offset=1;m.use_rim=True;m.use_even_offset=False
# Shape-key deformation preserved, actual modifier evaluated on every native pose.
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;o=next(o for o in s.objects if 'native connected shoulder and long mantle'in o.name and not o.hide_render)
obs=[next(a for a in s.objects if not a.hide_render and k in a.name.lower())for k in ['connected cc0 body','continuous fitted torso','native coherent woven continuous sash','native coherent single lower robe']]
cs=[a for a in s.objects if not a.hide_render and ('connected cloak woven toggle'in a.name or 'preserved outer'in a.name)]
rows=[];P=None
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();v,fs,e=geom(o);t=tree(v,fs);ts=[tree(q,g)for ob in obs for q,g,h in [geom(ob)]]
 c=[len(t.overlap(a))for a in ts]+[len(selfpairs(t,[set(a)for a in fs]))];cl=[]
 for ob in cs:
  q,g,_=geom(ob);ct=tree(q,g);d=[len(ct.overlap(a))for a in ts];inter=len(ct.overlap(t));near=[t.find_nearest(Vector(x))[3]*1000 for x in q[::5]]
  cl.append({'name':ob.name,'body_top_belt_lower':d,'cloth_overlap_pairs':inter,'cloth_min_gap_mm':float(min(near))})
 motion=float(np.linalg.norm(v-P,axis=1).max()*1000)if P is not None else 0;P=v.copy()
 deg=sum(1 for a in fs if len(a)>=3 and np.linalg.norm(np.cross(v[a[1]]-v[a[0]],v[a[2]]-v[a[0]]))<1e-12)
 rows.append({'frame':f,'mantle_contacts':c,'fasteners':cl,'max_vertex_frame_delta_mm':motion,'degenerate_first_triangles':deg})
 print(f,c,'fasteners',[(a['name'],a['body_top_belt_lower'],round(a['cloth_min_gap_mm'],2),a['cloth_overlap_pairs'])for a in cl],'deg',deg,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'role':role,'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':rows},indent=2))
