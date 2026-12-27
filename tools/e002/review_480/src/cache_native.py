"""Sample the existing Blender armatures, shape keys and geometry nodes in world space."""
from pathlib import Path
import bpy,sys,numpy as np,os,json,time,hashlib
from mathutils import Vector
D=Path('geo')
sources=json.load(open('assets/index.json'))
K='E002 / 008 • animated geometry'; L='Lakshmi unique elderly female body'
def keyframes(name):
 if name=='portrait':return sorted(set(range(1,1061,3))|{52,107,168,234,352,406,503,730,783,833,949,978,1057,1060})
 if name=='stove':return sorted(set(range(1,1201,3))|{1200,42,43,130,131,272,273,316,317,423,424,516,517,620,621,688,689,808,809,886,887,964,965,1060,1061})
 if name=='cup':return sorted(set(range(18,90,2))|{89,52,53})
 if name=='longcup':return list(range(89,138,4))
 if name=='opening':return sorted(set(range(1,217,2))|{88,128,192,216})
 if name=='thread':return sorted(set(range(25,121,2))|{120,82,64})
 if name=='pour':return sorted(set(range(1,97,2))|{18,19,22,26,27,62,63,65,66,96,48})
 if name=='arrival':return list(range(1,37))
def get(coll,k,n,t):
 a=np.empty(n,t)
 if n:coll.foreach_get(k,a)
 return a
def pts(e,m):
 return get(m.vertices,'co',len(m.vertices)*3,'f').reshape((-1,3))@np.asarray(e.matrix_world,dtype='f')[:3,:3].T+np.asarray(e.matrix_world.translation,dtype='f')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cache(name):
 start=time.monotonic();p=Path(sources[name]);src=h(p);root=D/name;root.mkdir(parents=True,exist_ok=True)
 grid=keyframes(name)
 key=hashlib.sha256((src+Path(__file__).read_text()+json.dumps(grid)).encode()).hexdigest()
 done=root/'valid.json'
 if done.exists() and json.loads(done.read_text())['key']==key and all((root/f'{f}.bin').is_file()for f in grid):print('HIT',name,flush=True);return
 bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.render.use_sequencer=False
 objs=[]
 for o in s.objects:
  if o.type not in ('MESH','CURVE','FONT','SURFACE'):continue
  if o.hide_render and not (o.animation_data and o.animation_data.action and any(c.data_path=='hide_render'for c in o.animation_data.action.fcurves)):continue
  if o.type=='CURVE' and 'attached silver' in o.name:o.data.bevel_resolution=0;o.data.resolution_u=2
  objs.append(o)
 data=[];ii=[];cc=[];tt=[];base=[];uv=[];verts=0;tris=0;live=[];metadata={};bad=set();lens=[]
 mats=[m.name for m in bpy.data.materials]+['none']
 for i,f in enumerate(grid):
  s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();vtx=[]
  for o in (objs if i==0 else live):
   e=o.evaluated_get(g);m=e.data if e.type=='MESH' else e.to_mesh()
   if not m:continue
   n=len(m.vertices);q=pts(e,m)
   if i==0:
    if not n:continue
    m.calc_loop_triangles();nt=len(m.loop_triangles)
    idx=get(m.loop_triangles,'vertices',3*nt,np.int32).reshape((-1,3))
    mi=get(m.loop_triangles,'material_index',nt,np.int32)
    col=np.ones((n,3),dtype='f')*.45
    ma=np.array([mats.index(mm.name)if mm else len(mats)-1 for mm in m.materials]or[len(mats)-1])
    mi=ma[mi.clip(0,len(ma)-1)]
    if o.name in (K,L):
     c=m.color_attributes.get('Cloth and skin'if o.name==K else 'Lakshmi painted skin and blouse')
     if c and c.domain=='POINT':col=get(c.data,'color',4*n,'f').reshape(n,4)[:,:3]
    if 'portrait painting' in o.name and m.uv_layers.active:
     a=m.uv_layers.active.data;tc=get(a,'uv',len(a)*2,'f').reshape(-1,2)
     col[get(m.loops,'vertex_index',len(m.loops),np.int32),:2]=tc
    moving=bool(o.parent or o.animation_data or o.constraints or len(o.modifiers) or getattr(o.data,'shape_keys',None) or o.data.animation_data or o.name.startswith('S3 ') or 'flame' in o.name)
    if moving:live.append(o)
    data.append([o.name,verts,n,tris,nt,moving,o.type])
    metadata[o.name]=(n,verts)
    ii.append(idx+verts);tt.append(mi);cc.append(col);base.append(q)
    verts+=n;tris+=nt
   else:
    n0,offset=metadata[o.name]
    if n!=n0:
     bad.add((o.name,n0,n))
     if n==0:q=np.zeros((n0,3),'f')-500
     else:q=q[np.linspace(0,n-1,n0).round().astype(int)]
   if e.hide_render:q[:]=-500
   if o in live:vtx.append(q)
   if e.type!='MESH':e.to_mesh_clear()
  if i==0:
   np.savez(root/'top.npz',indices=np.vstack(ii),mat=np.hstack(tt),col=np.vstack(cc),base=np.vstack(base))
   (root/'top.json').write_text(json.dumps([data,mats],ensure_ascii=False))
   print(name,'sampled',verts,tris,len(live),'dynamic',sum(y[2]for y in data if y[5]),flush=True)
  cam=s.camera
  bones=[]
  for obj,bns in [('Krishna actual source native rig',['Head','FarHand','NearHand','Chest','Neck']),('Lakshmi armature',['head','l-hand','r-hand','neck'])]:
   ob=bpy.data.objects[obj].evaluated_get(g);bones.extend([list(ob.matrix_world@ob.pose.bones[bn].head)for bn in bns])
  lens.append([f,cam.name,list(cam.matrix_world.translation),list(cam.matrix_world.to_quaternion()@Vector((0,0,-1))),cam.data.lens,cam.data.sensor_width,cam.data.sensor_height,bones])
  tmp=root/f'{f}.tmp';raw=np.vstack(vtx).astype('f')
  assert np.all(np.isfinite(raw))
  raw.tofile(tmp);os.replace(tmp,root/f'{f}.bin')
  if i%32==0 or f==grid[-1]:
   (root/'poses.json').write_text(json.dumps(lens))
   print('PROGRESS',name,i+1,len(grid),round(time.monotonic()-start,1),str(list(bad))[:213],flush=True)
 assert h(p)==src
 done.write_text(json.dumps({'key':key,'source':src,'frames':grid,'changes':list(bad),'size':raw.nbytes,'seconds':time.monotonic()-start}))
for k in sys.argv[sys.argv.index('--')+1:]:cache(k)
