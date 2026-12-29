"""Direct native evaluated triangle buffer; same ARC2 contract."""
import bpy,numpy as np,sys,pathlib,struct,hashlib,json
out=pathlib.Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
def fetch(data,prop,n,dim,dtype):
 a=np.empty(n*dim,dtype);data.foreach_get(prop,a);return a.reshape(n,dim) if dim>1 else a
def srgb(c):
 c=np.clip(c,0,1);return np.where(c<=.0031308,12.92*c,1.055*np.power(c,1/2.4)-.055)
def mat_info(m,me,name):
 nodes=list(m.node_tree.nodes) if m and m.use_nodes and m.node_tree else []
 c=tuple(m.diffuse_color[:3]) if m else (.55,.53,.5)
 for n in nodes:
  if n.type=='BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked:c=tuple(n.inputs['Base Color'].default_value[:3]);break
  if n.type=='EMISSION' and not n.inputs['Color'].is_linked:c=tuple(n.inputs['Color'].default_value[:3]);break
 named=[getattr(n,'layer_name','') or getattr(n,'attribute_name','') for n in nodes if n.type in ('VERTEX_COLOR','ATTRIBUTE')]
 named=[s for s in named if s];attr=next((me.color_attributes.get(n) for n in named if me.color_attributes.get(n)),None)
 transparent=any(n.type=='BSDF_TRANSPARENT' for n in nodes) and not any(n.type in ('BSDF_PRINCIPLED','BSDF_DIFFUSE','EMISSION') for n in nodes)
 if named and attr is None and not transparent:
  a=me.color_attributes.get('ARKIESTint');b=me.color_attributes.get('ARKIES_sRGB')
  if named==['ARKIES_tint'] and 'source fitted' in name and 'paint' in name and a and b and a.domain==b.domain and len(a.data)==len(b.data) and np.max(np.abs(fetch(a.data,'color',len(a.data),4,np.float32)-fetch(b.data,'color',len(b.data),4,np.float32)))<1e-7:attr=a
  else:raise RuntimeError('missing pigment '+str(named))
 if attr and attr.domain not in ('POINT','CORNER'):raise RuntimeError('unknown domain')
 return srgb(np.array(c)),attr,transparent,float(any(s in (m.name.lower() if m else '') for s in ('metal','gold','copper')))
skip=('floor','ground','backdrop','reference plane','render backdrop','shadow plane','stage platform','world plane','guide plane','reference ruler')
dtype=np.dtype([('v','<f4',(28,)),('id','<u4')]);count=0;oid=0
with out.open('wb') as f:
 f.write(b'ARC2'+struct.pack('<I',0))
 for ob in sorted(scene.objects,key=lambda x:x.name):
  name=ob.name.lower()
  if ob.type!='MESH' or ob.hide_render or any(s in name for s in skip):continue
  ev=ob.evaluated_get(dg);me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
  try:
   me.calc_loop_triangles();n=len(me.loop_triangles)
   if not n:continue
   M=np.array(ev.matrix_world);N=np.array(ev.matrix_world.to_3x3().inverted_safe().transposed())
   pos=fetch(me.vertices,'co',len(me.vertices),3,np.float32)@M[:3,:3].T+M[:3,3]
   extent=np.ptp(pos,axis=0)
   if extent[2]<.004 and max(extent[:2])>3:continue
   infos=[mat_info(m,me,name) for m in me.materials] or [(np.array([.55,.53,.5]),None,False,0)]
   # Match prior exporter: default color is already encoded.
   if not me.materials:infos=[((.55,.53,.5),None,False,0)]
   if all(k[2] for k in infos):continue
   oid+=1
   vv=fetch(me.loop_triangles,'vertices',n,3,np.int32);ll=fetch(me.loop_triangles,'loops',n,3,np.int32);pp=fetch(me.loop_triangles,'polygon_index',n,1,np.int32)
   mi=np.minimum(fetch(me.polygons,'material_index',len(me.polygons),1,np.int32)[pp],len(infos)-1)
   normals=fetch(me.corner_normals,'vector',len(me.corner_normals),3,np.float32)@N.T
   normlen=np.linalg.norm(normals,axis=1);normals/=np.maximum(normlen[:,None],1e-10)
   if np.any(normlen<1e-4):
    pn=fetch(me.polygons,'normal',len(me.polygons),3,np.float32)@N.T;pn/=np.maximum(np.linalg.norm(pn,axis=1)[:,None],1e-10)
    npols=fetch(me.loops,'vertex_index',len(me.loops),1,np.int32) # fallback below at triangle corner granularity
   keep=np.ones(n,bool);a=np.zeros((n,3,9),np.float32);a[:,:,:3]=pos[vv];a[:,:,3:6]=normals[ll]
   if np.any(normlen<1e-4):a[:,:,3:6]=np.where((normlen[ll]<1e-4)[:,:,None],pn[pp,None,:],a[:,:,3:6])
   metal=np.zeros(n,np.float32)
   for i,(c,attr,transparent,mt) in enumerate(infos):
    q=mi==i
    if transparent:keep[q]=False;continue
    metal[q]=mt
    if attr:
     colors=srgb(fetch(attr.data,'color',len(attr.data),4,np.float32)[:,:3]);a[q,:,6:]=colors[(vv if attr.domain=='POINT' else ll)[q]]
    else:a[q,:,6:]=c
   buf=np.empty(np.count_nonzero(keep),dtype=dtype);buf['v'][:,:27]=a[keep].reshape(-1,27);buf['v'][:,27]=metal[keep];buf['id']=oid
   assert np.isfinite(buf['v']).all();f.write(buf.tobytes());count+=len(buf)
  finally:ev.to_mesh_clear()
 f.seek(4);f.write(struct.pack('<I',count))
assert count>1000
print('FAST EXPORTED',scene.frame_current,count,oid,flush=True)
