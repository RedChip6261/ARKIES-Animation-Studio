import os
import bpy,numpy as np,sys,os,math,json
from mathutils import Vector
from pathlib import Path
base=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else Path(os.environ.get('ARKIES_NATIVE_INPUT',str(Path.cwd()/'native_inputs')));out=Path(os.environ.get('ARKIES_FORMULA_WORKDIR',str(Path.cwd())))/'results';out.mkdir(exist_ok=True)
for path in sorted(base.glob('*.blend')):
 if not (path.name.endswith('_native_expression_rig.blend') or path.name.endswith('_formula_final.blend') or path.name.endswith('_formula_refined.blend')):continue
 if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+2 and not any(path.name.startswith(r+'_') for r in sys.argv[sys.argv.index('--')+2:]):continue
 role=path.name.split('_native')[0].split('_formula_final')[0].split('_formula_refined')[0];bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();data={};metadata=[]
 for idx,o in enumerate(x for x in scene.objects if x.type=='MESH' and not x.hide_render):
  e=o.evaluated_get(d);m=e.to_mesh();m.calc_loop_triangles();N=len(m.vertices);p=np.empty(N*3,dtype='f');norm=np.empty(N*3,dtype='f');m.vertices.foreach_get('co',p);m.vertices.foreach_get('normal',norm);p=p.reshape(-1,3);norm=norm.reshape(-1,3);tr=np.empty(len(m.loop_triangles)*3,dtype='i');m.loop_triangles.foreach_get('vertices',tr);tr=tr.astype('u4');hide=m.attributes.get('CZ_hidden_old_brow');
  hidden_ids=set(o.get('CZ_hidden_brow_polygon_indices',[]));
  if not hidden_ids and hide: hidden_ids={i for i,x in enumerate(hide.data) if x.value}
  if hidden_ids:
   visible=np.array([t.polygon_index not in hidden_ids for t in m.loop_triangles],dtype=bool);tr=tr.reshape(-1,3)[visible].ravel()
  col=np.empty(N*4,dtype='f');a=m.color_attributes.get('ARKIES_sRGB') or m.color_attributes.get('ARKIES_tint') or m.color_attributes.get('ARKIESTint') or m.color_attributes.get('Pigment');a.data.foreach_get('color_srgb',col) if a and a.domain=='POINT' else col.fill(.45);col=col.reshape(-1,4)[:,:3];
  W=np.array(e.matrix_world,dtype='f');p=p@W[:3,:3].T+W[:3,3];norm=norm@np.linalg.inv(W[:3,:3]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-12)
  p=p[:,[0,2,1]];p[:,2]*=-1;norm=norm[:,[0,2,1]];norm[:,2]*=-1; p/=0.003
  # Original Weave masks are object-specific. Native assets have no style attribute;
  # this is an authored adapter, not a claim that the original masks are present.
  shine=.052;edge=.85
  if 'Hair' in o.name or 'scalp' in o.name.lower():
   shine=.08;edge=.55
   # The source shader assumes outward facing normals. Reorient native open scalp strips against their own head center.
   center=(p.min(0)+p.max(0))*.5;wrong=np.sum(norm*(p-center),axis=1)<0;norm[wrong]*=-1
  if 'Sunforge • surface fitted brow' in o.name or 'Sunforge • source fitted' in o.name:shine=-1;edge=0
  elif 'eye, lids' in o.name:shine=-1;edge=0
  elif 'sculpt details' in o.name:shine=.028;edge=.10
  elif 'bangles' in o.name or 'jewel' in o.name.lower():shine=.35;edge=.35
  elif 'Wardrobe' in o.name:shine=.023;edge=.8
  style=np.tile([edge,shine],(N,1)).astype('f'); data[f'v{idx}']=np.concatenate([p,norm,col,style],axis=1).astype('f');data[f'i{idx}']=tr
  metadata.append(dict(name=o.name,vertices=N,triangles=len(tr)//3,range=[p.min(axis=0).tolist(),p.max(axis=0).tolist()],colorMedian=np.median(col,axis=0).tolist(),edge=edge,shine=shine));e.to_mesh_clear()
 np.savez_compressed(out/(role+'.npz'),**data);json.dump(metadata,open(out/(role+'_meta.json'),'w'),indent=2);print(role,len(metadata),sum(x['vertices'] for x in metadata),flush=True)
