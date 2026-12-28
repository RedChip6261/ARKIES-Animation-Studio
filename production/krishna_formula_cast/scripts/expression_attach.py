"""Preserve actual original native facial drivers on the source-fitted brows.
Each brow vertex receives support-weighted source skin shape deltas and the same facial_ driver.
Verify native evaluated meshes at neutral + all existing facial expression endpoints.
"""
import os
import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(os.environ.get('ARKIES_FORMULA_WORKDIR',str(pathlib.Path.cwd())));O=D/'formula_final';R=D/'expression_qa';R.mkdir(exist_ok=True)
def pcoords(o):return np.array([v.co[:] for v in o.data.vertices],dtype='f')
def tc(o):return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False,epsilon=0)
def process(path):
 role=path.name.split('_formula_final')[0];bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene;arm=next((x for x in s.objects if x.type=='ARMATURE'),None);skin=next((o for o in s.objects if o.type=='MESH' and 'integrated' in o.name.lower() and 'body' in o.name.lower()),None);brows=[o for o in s.objects if o.type=='MESH' and o.name.startswith('Sunforge • surface fitted brow')];
 if not skin or not arm or not skin.data.shape_keys or not brows:print(role,'no source facial keys',flush=True);return
 # Source rig facial keys and exact skin support. Use actual nearest skin polygon, not a copied rig.
 for k in arm.keys():
  if k.startswith('facial_'):arm[k]=0.0
 arm.update_tag();bpy.context.view_layer.update();base=pcoords(skin);skkeys=skin.data.shape_keys.key_blocks;rest=np.array([v.co[:] for v in skkeys[0].data],dtype='f');T=tc(skin);keys=[k for k in skkeys[1:] if 'facial_'+k.name in arm];
 for o in brows:
  if o.data.shape_keys:continue
  P=pcoords(o);supports=[]
  for v in P:
   hit,n,idx,dist=T.find_nearest(Vector(v));indices=np.array(skin.data.polygons[idx].vertices);q=base[indices];w=1/(np.linalg.norm(q-np.array(hit),axis=1)+.00015);w/=w.sum();supports.append((indices,w))
  o.shape_key_add(name='Basis')
  for key in keys:
   delta=np.array([v.co[:] for v in key.data],dtype='f')-rest;pd=np.array([np.sum(delta[ix]*w[:,None],axis=0)for ix,w in supports],dtype='f');k=o.shape_key_add(name=key.name);k.data.foreach_set('co',(P+pd).ravel());driver=k.driver_add('value').driver;driver.type='SCRIPTED';d=driver.variables.new();d.name='expression';d.type='SINGLE_PROP';d.targets[0].id=arm;d.targets[0].data_path='["facial_'+key.name+'"]';driver.expression='expression'
 checks={};baseb={o.name:pcoords(o) for o in brows}
 for key in [None]+keys:
  if key:arm['facial_'+key.name]=1.;arm.update_tag();bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get();sk=skin.evaluated_get(dg);T=tc(sk);checks[key.name if key else 'neutral']={}
  for o in brows:
   E=o.evaluated_get(dg);q=pcoords(E);dist=[];signed=[]
   for v in q:
    h,n,i,d=T.find_nearest(Vector(v));dist.append(d);signed.append((Vector(v)-h).dot(n))
   checks[key.name if key else 'neutral'][o.name]={'max_motion_mm':float(np.linalg.norm(q-baseb[o.name],axis=1).max()*1000),'nearest_skin_mm':[float(min(dist)*1000),float(max(dist)*1000)],'signed_offset_mm':[float(min(signed)*1000),float(max(signed)*1000)],'inside_vertices':sum(v<-.00015 for v in signed)}
  if key:arm['facial_'+key.name]=0.;arm.update_tag();bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True);json.dump({'role':role,'source_facial_keys':[k.name for k in keys],'checks':checks,'candidate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'scope':'Actual neutral & native expression endpoint checks on fitted eyebrow surfaces; not all-motion/whole-cast collision approval.'},open(R/(role+'_brow_expression_QA.json'),'w'),indent=2);print(role,len(keys),[(i,max(x['inside_vertices'] for x in v.values()))for i,v in checks.items()],flush=True)
for p in sorted(O.glob('*_formula_final.blend')):
 try:process(p)
 except Exception as e:print(p.name,'ERROR',repr(e),flush=True);import traceback;traceback.print_exc()
