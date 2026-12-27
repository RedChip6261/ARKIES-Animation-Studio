"""Build actual editable Blender construction meshes from independent Three.js position arrays.
This diagnostic catalog intentionally does not claim animation-rig, topology or contact approval.
"""
import os,sys,json,math,hashlib
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Quaternion
out=Path('../native_drafts').resolve(); rows=json.load(open(out/'manifest.json'))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.context.scene.render.engine='BLENDER_WORKBENCH'
root=bpy.data.collections.new('ARKIES WIP native construction catalog');bpy.context.scene.collection.children.link(root)
records=[]
def color(s):return np.array([int(s[i:i+2],16)/255 for i in (1,3,5)],dtype=np.float32)
def sphere(c,shape,theta=0,revs=16,levels=12):
 c=np.asarray(c);r=np.asarray(shape);a=np.linspace(0,2*math.pi,revs,endpoint=False);b=np.linspace(-math.pi/2,math.pi/2,levels+1);p=np.asarray([[r[0]*math.cos(v)*math.cos(u),r[1]*math.cos(v)*math.sin(u),r[2]*math.sin(v)] for v in b for u in a])
 if theta:
  q=np.array([[math.cos(theta),0,math.sin(theta)],[0,1,0],[-math.sin(theta),0,math.cos(theta)]])
  p=p@q.T
 t=[]
 for i in range(levels):
  for j in range(revs):
   aa=i*revs+j;bb=i*revs+(j+1)%revs;cc=bb+revs;dd=aa+revs
   t.extend([[aa,bb,cc],[aa,cc,dd]])
 return p+c,np.asarray(t,dtype=np.int32)
def tube(path,radii,sides=12):
 p=np.asarray(path);v=[];f=[]
 for i,x in enumerate(p):
  axis=p[min(i+1,len(p)-1)]-p[max(i-1,0)];axis/=np.linalg.norm(axis)
  side=np.cross(axis,[0,1,0]);side/=np.linalg.norm(side) or 1; other=np.cross(axis,side)
  for a in np.linspace(0,2*math.pi,sides,endpoint=False):v.append(x+radii[i]*(math.cos(a)*side+math.sin(a)*other))
 for i in range(len(p)-1):
  for j in range(sides):
   a=i*sides+j;b=i*sides+(j+1)%sides;f.extend([[a,b,b+sides],[a,b+sides,a+sides]])
 return np.asarray(v),np.asarray(f,dtype=np.int32)
def build_native(id,points,faces,cols,status):
 # Exact 3D geometry comes through Blender as an actual editable mesh.
 # Welding only identical coordinates+colors; original raw triangles preserved except degenerate faces.
 points=np.asarray(points,np.float32);cols=np.asarray(cols,np.float32)
 u,inv=np.unique(np.round(np.column_stack([points,cols]),6),axis=0,return_inverse=True)
 ff=inv[np.asarray(faces,np.int32)]
 valid=(ff[:,0]!=ff[:,1])&(ff[:,1]!=ff[:,2])&(ff[:,2]!=ff[:,0])
 ff=ff[valid]
 mesh=bpy.data.meshes.new(id+' | independent geometry');mesh.from_pydata(u[:,:3].tolist(),[],ff.tolist());mesh.update()
 co=mesh.color_attributes.new(name='Review palette',type='FLOAT_COLOR',domain='POINT')
 co.data.foreach_set('color',np.column_stack([u[:,3:],np.ones(len(u),np.float32)]).astype(np.float32).ravel())
 for poly in mesh.polygons:poly.use_smooth=True
 obj=bpy.data.objects.new(id+' | RED construction',mesh);root.objects.link(obj)
 obj['approval']=status
 bpy.context.view_layer.update();ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
 ep=np.empty(len(ev.data.vertices)*3,dtype=np.float32);ev.data.vertices.foreach_get('co',ep);ep=ep.reshape(-1,3)
 ev.data.calc_loop_triangles()
 et=np.empty(len(ev.data.loop_triangles)*3,dtype=np.int32);ev.data.loop_triangles.foreach_get('vertices',et);et=et.reshape(-1,3)
 ec=np.empty(len(ev.data.vertices)*4,dtype=np.float32);ev.data.color_attributes['Review palette'].data.foreach_get('color',ec);ec=ec.reshape(-1,4)[:,:3].copy()
 assert np.isfinite(ep).all() and np.isfinite(ec).all() and len(et)>0
 np.savez_compressed(out/(id+'.npz'),p=ep,c=ec,tri=et)
 records.append(dict(id=id,vertices=len(ep),triangles=len(et),bounds=[ep.min(0).tolist(),ep.max(0).tolist()],nativeSHA=hashlib.sha256(ep.tobytes()+et.tobytes()).hexdigest(),status=status))
 # all characters kept separately in scene (visible only one by default to avoid accidental crowd overlap)
 obj.hide_render=True;obj.hide_set(True)
for r in rows:
 id=r['id'];d=r['design'];pts=np.fromfile(out/r['positionsFile'],dtype=np.float32).reshape(-1,3)
 p=pts[:,[0,2,1]].copy();p[:,1]*=-1
 cols=np.tile(color(d['skin']),(len(p),1));cols[r['hairStart']//3:r['hairEnd']//3]=color(d['hairc'])
 cols[r['clothStart']//3:]=color(d['colors'][0])
 shell=0
 for typ,a,b in r['clothMarks']:
  if typ=='shell':
   # differentiated lower / sleeves / upper panels, preserves authored palette
   cols[a//3:b//3]=color(d['colors'][0] if shell<=1 else d['colors'][1]);shell+=1
  else:cols[a//3:b//3]=color(d['colors'][2])
 eyes=[]
 for typ,a,b in r['organMarks']:
  palette={'eye':'#E9D7C6','lid':'#5D3830','brow':d['hairc'],'lip':'#994F42'}
  cols[a//3:b//3]=color(palette[typ])
  if typ=='eye':eyes.append(p[a//3:b//3].copy())
 ff=np.arange(len(p),dtype=np.int32).reshape(-1,3)
 # 3-D pupils, not 2-D overlays: tangent on actual extracted corneal geometry.
 for eye in eyes:
  if not len(eye):continue
  mn,mx=eye.min(0),eye.max(0);x,z=(mn[[0,2]]+mx[[0,2]])*.5;y=mn[1]-.0008
  rad=max(.0026,(mx[0]-mn[0])*.29)
  pp,tt=sphere([x,y,z],[rad,rad*.55,rad],revs=14,levels=8)
  new=np.tile(color('#352322'),(len(pp),1));ff=np.vstack((ff,tt+len(p)));p=np.vstack((p,pp));cols=np.vstack((cols,new))
 build_native(id,p,ff,cols,r['status'])
# Chinni: independent nonhuman character; explicit orange spirit-cub construction topology.
p=[];f=[];c=[]
def add(geom,h):
 v,t=geom;off=sum(len(x) for x in p);p.append(v);f.append(t+off);c.append(np.tile(color(h),(len(v),1)))
orange='#D97834';cream='#F4C18A';dark='#5A3226';gold='#E5A55C'
# crouched monkey: two hind feet are planted, forepaws low; face separate muzzle and cheek pads.
add(sphere([0,.006,.168],[.068,.055,.10]),orange)
add(sphere([0,-.027,.181],[.052,.036,.072]),cream)
add(sphere([0,-.033,.317],[.071,.062,.076]),orange)
add(sphere([0,-.084,.289],[.045,.035,.034]),cream)
add(sphere([0,-.109,.306],[.016,.013,.010]),dark)
for s in [-1,1]:
 add(sphere([s*.068,-.020,.334],[.026,.023,.035]),orange)
 add(sphere([s*.075,-.034,.334],[.016,.013,.024]),cream)
 add(sphere([s*.028,-.087,.342],[.020,.016,.021]),cream)
 add(sphere([s*.029,-.100,.344],[.011,.008,.016]),'#39252B')
 add(sphere([s*.025,-.106,.350],[.0032,.0016,.004]),'#FFF3DD')
 # tapered limbs from separate anatomically meaningful paths 
 add(tube([[s*.049,-.008,.205],[s*.081,-.024,.15],[s*.094,-.044,.083],[s*.084,-.063,.033]],[.023,.021,.017,.012]),orange)
 add(sphere([s*.084,-.066,.022],[.025,.030,.020]),orange)
 add(tube([[s*.052,.019,.115],[s*.089,.037,.079],[s*.079,-.005,.034]],[.031,.026,.017]),orange)
 add(sphere([s*.080,-.016,.020],[.030,.037,.017]),cream)
# curled tail, independently authored centerline.
theta=np.linspace(0,math.pi*1.65,34);path=[]
for i,t in enumerate(theta):
 q=i/(len(theta)-1);path.append([.012+.060*math.sin(t),.054+.079*(1-math.cos(t)),.111+.103*(1-math.cos(t))])
add(tube(path,np.linspace(.014,.007,len(path)),16),orange)
# forehead tuft and chest fur 
for x in [-.024,0,.024]:add(tube([[x,-.008,.375],[x*.8,-.015,.396],[x*.6,-.008,.420]],[.016,.011,.002]),gold)
build_native('chinni',np.concatenate(p),np.concatenate(f),np.concatenate(c),'DRAFT ONLY — separately authored spirit cub geometry, no rig')
# Save actual editable source, no original master touched.
bpy.context.scene['review_warning']='RED construction catalog only; no character replacement or animation authorization.'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'ARKIES_35_WIP_Construction_Meshes.blend'),compress=True)
(out/'blender_geometry_qa.json').write_text(json.dumps({'records':records,'unique_hashes':len(set(x['nativeSHA'] for x in records)),'count':len(records)},indent=2))
print('BLENDER NATIVE MESHES',len(records),'UNIQUE',len(set(x['nativeSHA'] for x in records)))
