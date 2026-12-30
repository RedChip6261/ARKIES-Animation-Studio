"""Build compact per-role pose streams from evaluated native geometry."""
from pathlib import Path
import numpy as np, struct, json, re, sys, os
root=Path(__file__).resolve().parents[1]
def category(n):
 n=n.lower()
 def has(rx):return re.search(rx,n)
 if has('eye|gaze|lash|lid|brow|kumkum|expression'):return 1
 if has('hair|scalp|locks|temple|coil|silver foundation|moustache|beard|stubble|tuft|groom|braid|fringe'):return 2
 if has('body|anatomy|sculpt|face|skin|lips|age and|pinna|simian|portrait'):return 3
 if has('gold|silver wire|stud|bangle|clasp|brass|signet|metal|crown|pendant|armour|armor|seal|gem|bell|pin|torque'):return 4
 if has('weave|border|trim|piping|edg|cord|sash|hem|ribbon|belt|braiding'):return 5
 return 6
def inspect_geom(ps):
 v=np.concatenate(ps)
 return v.min(0),v.max(0)
def header(f,props,faces,ps,num,eye):
 lo,hi=inspect_geom(ps);h=hi[2]-lo[2]
 center=(lo+hi)*.5;center[0]=0
 center[1]=eye[1]+.052*h if h>.7 else .023
 tr=np.concatenate(faces).astype('<u4');a=np.concatenate(props).astype('<f4')
 assert np.isfinite(a).all() and tr.max()<len(a) and tr.min()>=0 and len(a)==sum(map(len,ps))
 f.write(struct.pack('<4s3I7f',b'ARC3',len(a),len(tr),num,*center,h,*eye))
 f.write(a);f.write(tr)
 return dict(vertices=len(a),triangles=len(tr),height=float(h),bbox=[lo.tolist(),hi.tolist()],frames=num)
def props_for(cs,idx,kind):
 return np.column_stack((cs[:,:3],np.full(len(cs),idx*16+kind,dtype='f')))
def raw(arr,prop,count,k):
 x=np.empty((count,k),np.float32); arr.foreach_get(prop,x.ravel());return x
def norm_verts(mesh,world):
 v=raw(mesh.vertices,'co',len(mesh.vertices),3);n=raw(mesh.vertices,'normal',len(mesh.vertices),3)
 return v@world[:3,:3].T+world[:3,3],n@np.linalg.inv(world[:3,:3])
def export_scene(role,frames,dst):
 import bpy
 sc=bpy.context.scene;sc.frame_set(frames[0])
 dg=bpy.context.evaluated_depsgraph_get()
 objs=sorted([o for o in sc.objects if o.type=='MESH' and not o.hide_render],key=lambda o:o.name)
 items=[];eye=[];props=[];faces=[];ps=[];start=0
 for i,obj in enumerate(objs):
  ev=obj.evaluated_get(dg);m=ev.data;nv=len(m.vertices)
  if nv==0:continue
  m.calc_loop_triangles();idx=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',idx.ravel())
  if not len(idx):continue
  at=m.color_attributes.get('Loom') or m.color_attributes.get('Pigment') or m.color_attributes.get('ARKIES_sRGB') or m.color_attributes.get('ARKIES_tint') or m.color_attributes.get('ARKIESTint')
  if not at or at.domain!='POINT':raise ValueError('No point pigment '+obj.name)
  cs=raw(at.data,'color_srgb',nv,4)
  v,n=norm_verts(m,np.array(ev.matrix_world,dtype='f'))
  if re.search('eye paint|Gaze |glossy eye',obj.name):eye.append(v.mean(0))
  props.append(props_for(cs,i+1,category(obj.name)));faces.append(idx+start);ps.append(v)
  items.append((obj,nv));start+=nv
 if not eye:raise RuntimeError('Missing eyes')
 with open(dst,'wb') as f:
  info=header(f,props,faces,ps,len(frames),np.mean(eye,axis=0))
  frame=np.empty((start,6),dtype='f')
  for fr in frames:
   sc.frame_set(fr);start=0
   for obj,nv in items:
    ev=obj.evaluated_get(dg);m=ev.data
    if len(m.vertices)!=nv:raise RuntimeError('Topology changed: '+obj.name)
    p,n=norm_verts(m,np.array(ev.matrix_world,dtype='f'))
    frame[start:start+nv,:3]=p;frame[start:start+nv,3:]=n;start+=nv
   assert np.isfinite(frame).all()
   f.write(frame)
 info['objects']=[o.name for o,n in items]
 info['frames_native']=list(frames)
 return info
def lead(role,files,dst):
 def get(path):
  d=path.read_bytes();k=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+k]);off=28+k
  def read(id):
   a=g['accessors'][id];b=g['bufferViews'][a['bufferView']];pos=off+b['byteOffset'];return np.frombuffer(d,dtype=('<f4' if a['componentType']==5126 else '<u4'),count=b['byteLength']//4,offset=pos).reshape(-1,3)
  ps=[];ns=[];faces=[];props=[];idx=0
  for i,m in enumerate(g['meshes']):
   p=m['primitives'][0];attr=p['attributes']
   xyz=read(attr['POSITION']);norm=read(attr['NORMAL']);rgb=read(attr['COLOR_0']);tri=read(p['indices'])
   # The original exporter keeps spare buffer capacity. Trim unused triangles.
   tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,0]!=tri[:,2])&(tri[:,1]!=tri[:,2])]
   q=xyz[:,[0,2,1]];q[:,1]*=-1;n=norm[:,[0,2,1]];n[:,1]*=-1
   N=tri.max()+1;ps.append(q[:N]);ns.append(n[:N]);faces.append(tri+idx);idx+=N
   c=np.power(np.clip(rgb[:N],0,1),1/2.2)
   props.append(props_for(c,i+1,category(m['name'])))
  return props,faces,ps,ns
 with open(dst,'wb') as f:
  for ix,file in enumerate(files):
   props,faces,ps,ns=get(file)
   # Each call to the procedural engine can retessellate a pose. Store a complete packet.
   info=header(f,props,faces,ps,1,ps[1].mean(0))
   xyzn=np.column_stack((np.concatenate(ps),np.concatenate(ns))).astype('f')
   assert np.isfinite(xyzn).all()
   xyzn.tofile(f)
 return info
if __name__=='__main__':
 if '--' not in sys.argv:
  for r in ['krishna','shiva']:
   print(r,lead(r,[root/'leads'/(r+'.glb')],root/'cache'/(r+'.arc')))
   if len(sys.argv)>1:lead(r,sorted((root/'cache').glob(r+'-*.glb'))[:int(sys.argv[1])],root/'cache'/(r+'.poses'))
 else:
  import bpy
  a=sys.argv[sys.argv.index('--')+1:]
  for r in a[1:]:
   bpy.ops.wm.open_mainfile(filepath=str(root/'models'/(r+'.blend')),load_ui=False)
   frames=list(range(*map(int,a[0].split(':'))))
   print(r,export_scene(r,frames,root/'cache'/(r+'.arc'))['height'],flush=True)
