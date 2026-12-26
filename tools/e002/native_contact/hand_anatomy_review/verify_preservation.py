import bpy,numpy as np,json,sys
from pathlib import Path
s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');b=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));p=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));h=next(o for o in s.objects if o.name.endswith('animated geometry'));c=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render)
path=str(Path(sys.argv[sys.argv.index('--')+1]).resolve());names=[o.name for o in (r,b,p,h,c)]
with bpy.data.libraries.load(path,link=False)as (src,dst):
 assert all(n in src.objects for n in names);dst.objects=names
rr,bb,pp,hh,cc=dst.objects
co=lambda o:np.array([v.co[:]for v in(o.data.shape_keys.key_blocks[0].data if o.data.shape_keys else o.data.vertices)]);pol=lambda o:[tuple(f.vertices)for f in o.data.polygons];a=co(bb);z=co(b);d=np.linalg.norm(a-z,axis=1);keep=d>1e-7;assert np.array_equal(np.array([v.co[:]for v in h.data.vertices]),np.array([v.co[:]for v in hh.data.vertices]));assert pol(h)==pol(hh);assert np.array_equal(co(c),co(cc))and pol(c)==pol(cc);assert pol(b)==pol(bb)and len(a)==len(z)
# Preserve exact native rest skeleton and all face-relative shape-key deltas.
bones={q.name:np.array(q.matrix_local)for q in r.data.bones};assert bones.keys()=={q.name for q in rr.data.bones};assert all(np.array_equal(bones[q.name],np.array(q.matrix_local))for q in rr.data.bones)
key_drift={}
for k in b.data.shape_keys.key_blocks:
 old=bb.data.shape_keys.key_blocks[k.name];q=np.array([v.co[:]for v in k.data])-z;u=np.array([v.co[:]for v in old.data])-a;key_drift[k.name]=float(np.max(np.linalg.norm(q-u,axis=1)))
proxy_delta=np.linalg.norm(co(p)-co(b),axis=1);assert proxy_delta.max()<1e-6
names1={g.index:g.name for g in b.vertex_groups};names0={g.index:g.name for g in bb.vertex_groups};changed_weights=[];err=[]
for v,u in zip(b.data.vertices,bb.data.vertices):
 x={names1[g.group]:g.weight for g in v.groups if names1[g.group] in bones};y={names0[g.group]:g.weight for g in u.groups if names0[g.group]in bones}
 if any(abs(x.get(k,0)-y.get(k,0))>1e-4 for k in set(x)|set(y)):changed_weights.append(v.index);err.append(abs(sum(x.values())-1.0))
assert all(abs(q)<1e-6 for q in err)
assert max(key_drift.values())<1e-6
result={'vertices':len(a),'faces':len(pol(b)),'same_topology':True,'changed_position_vertices':int(keep.sum()),'unchanged_position_vertices':int((~keep).sum()),'changed_weight_vertices':len(changed_weights),'weight_sum_error_max':max(err),'maximum_rest_delta_mm':float(d.max()*1000),'skin_collision_proxy_max_delta_mm':float(proxy_delta.max()*1000),'facial_relative_shape_key_drift_mm':{n:x*1000 for n,x in key_drift.items()},'original_rest_bones_unchanged':True,'exact_krishna_geometry_unchanged':True,'exact_saree_rest_geometry_unchanged':True}
Path('hand_anatomy_preservation_qa.json').write_text(json.dumps(result,indent=2));print('PRESERVATION',result,flush=True)
