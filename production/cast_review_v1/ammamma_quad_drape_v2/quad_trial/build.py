import os
import bpy,numpy as np,json,sys,hashlib
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path(os.environ['ARKIES_AMMAMMA_STUDIO']).resolve();meta=json.load(open(P/'work/parts.json'));secs=meta['sections']
d0=np.load(P/'work/actor.npz');tri=d0['tri'];colors=d0['tint'];data=np.load('quad_trial/design.npz')
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='73aec46e89420c90d7060e8f76bd67d47686d803126b0dd39520c590614239c3', 'Exact source required'
scene=bpy.context.scene
def co(obj):
 p=np.empty((len(obj.data.vertices),3),'f');obj.data.vertices.foreach_get('co',p.ravel());return p
def sec(i):n,a,b,c,d,k=secs[i];return tri[c:c+d,:3]
def topo(t):
 ids,iv=np.unique(t.reshape(-1),return_inverse=True);q=iv.reshape(-1,3).tolist()
 return lambda p:BVHTree.FromPolygons(p[ids].tolist(),q,all_triangles=True,epsilon=0)
def sample(f):
 scene.frame_set(f);g=bpy.context.evaluated_depsgraph_get();p=np.empty((len(colors),3),'f')
 for name,a,n,*_ in secs:
  obj=bpy.data.objects[name].evaluated_get(g);obj.data.vertices.foreach_get('co',p[a:a+n].ravel())
 return p
frames=[2,51,85,136,166,228,275,282,307,309,348]
# Preserve exact baseline evaluations; 11 representative native pose checks, not full animation.
base={f:sample(f)for f in frames};old_meshes={}
new_tri={}
new_tint=colors.copy()
def garment(i,k,r,c,periodic):
 name,a,n,t0,nt,bone=secs[i];o=bpy.data.objects[name];old=o.data;old_meshes[name]=old
 verts=data[k].astype('f');assert len(verts)==n
 # Real quad grid, closed skirt circumference, continuous open pallu.
 rr=np.arange(r*c,dtype='i').reshape(r,c);nn=np.roll(rr,-1,axis=0);rows=r if periodic else r-1
 quads=np.stack([rr[:rows,:-1],rr[:rows,1:],nn[:rows,1:],nn[:rows,:-1]],-1).reshape(-1,4)
 # Preserve original materials and gold band mode through source parameter column.
 raw=tri[t0:t0+nt,3].reshape(r-1,c-1,2)[:,:,0]
 mat=np.vstack([raw,raw[:1]]) if periodic else raw
 new=bpy.data.meshes.new(name+' • Quad loft review');new.from_pydata(verts.tolist(),[],quads.tolist());new.update()
 for ma in old.materials:new.materials.append(ma)
 new.polygons.foreach_set('material_index',mat.ravel().astype('i'));new.polygons.foreach_set('use_smooth',np.ones(len(quads),bool))
 tint=colors[a:a+n] if i==2 else data['skirtcolor'];new_tint[a:a+n]=tint
 lin=np.where(tint<=.04045,tint/12.92,((tint+.055)/1.055)**2.4)
 ca=new.color_attributes.new('Pigment','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.column_stack([lin,np.ones(n,'f')]).astype('f').ravel())
 # True UVs on quads; continuous seam wraps to 1 on last skirt face.
 uv=new.uv_layers.new(name='Handloom UV')
 uvdata=[]
 for face,ids in enumerate(quads):
  row=face//(c-1);col=face%(c-1)
  v0=row/(r if periodic else r-1);v1=(row+1)/(r if periodic else r-1)
  u0=col/(c-1);u1=(col+1)/(c-1)
  uvdata.extend([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
 uv.data.foreach_set('uv',np.array(uvdata,'f').ravel())
 o.data=new
 vg=o.vertex_groups.get(bone)
 if vg is None:vg=o.vertex_groups.new(name=bone)
 vg.add(list(range(n)),1.,'REPLACE')
 # Render with same C++ triangulation diagonal as original regular cell pattern.
 tt=np.stack([quads[:,[0,1,3]],quads[:,[3,1,2]]],1).reshape(-1,3)+a
 pack=np.zeros((len(tt),7),'i');pack[:,:3]=tt;pack[:,3]=np.repeat(mat.ravel(),2)
 new_tri[i]=pack
 print(name,'quads',len(quads),'vertices',n,'UV',len(uv.data),flush=True)
garment(2,'pallu',301,101,False);garment(4,'skirt',420,75,True)
for i,k in [(3,'mango'),(5,'hem')]:
 name,a,n,*_=secs[i];o=bpy.data.objects[name];q=data[k].astype('f');assert len(q)==n;o.data.vertices.foreach_set('co',q.ravel());o.data.update()
# Build C++ order-compatible packet with actual loft topology and unchanged other meshes.
parts=[]
for i,s in enumerate(secs):
 if i in new_tri:parts.append(new_tri[i])
 else:parts.append(tri[s[3]:s[3]+s[4]])
nt=np.concatenate(parts);np.savez_compressed('quad_trial/render_packet.npz',tint=new_tint,tri=nt)
# Build cross-contact experiment and self evidence with triangulations of actual quads.
def selfset(t,p):
 tree=topo(t)(p);res=set()
 for x,y in tree.overlap(tree):
  if x>=y or (t[x,None,:]==t[y,:,None]).any():continue
  res.add((x,y))
 return res
pp=d0['xyz'];x,y,z=pp.T
def masks(t,bo):return t[bo[t].all(1)]
def map_t(t2,t4):
 return {'pallu':t2,'skirt':t4,'body':sec(0),'blouse':sec(1),'rearP':masks(t2,(y>.09)&(z<1.27)),'rearS':masks(t4,y>.06),'frontP':masks(t2,(y<.09)&(z<1.30))}
pairs=[('rearP','rearS'),('rearP','body'),('rearP','blouse'),('rearS','body'),('rearS','blouse'),('frontP','body'),('frontP','blouse'),('pallu','skirt'),('skirt','body'),('pallu','body'),('pallu','blouse'),('skirt','blouse')]
ts0=map_t(sec(2),sec(4));ts1=map_t(new_tri[2][:,:3],new_tri[4][:,:3])
def contact(p,ts):
 trees={k:topo(t)(p)for k,t in ts.items()}
 return [len(trees[a].overlap(trees[b]))for a,b in pairs]
results=[];selfr=[]
Path('quad_trial/eval').mkdir(exist_ok=True)
unchanged=np.ones(len(pp),bool)
for i in [2,3,4,5]:a,n=secs[i][1:3];unchanged[a:a+n]=False
for f,q in base.items():
 v=sample(f);v.tofile(f'quad_trial/eval/{f:04}.bin')
 row={'f':f,'baseline':contact(q,ts0),'candidate':contact(v,ts1),'noncloth_equal':bool(np.array_equal(q[unchanged],v[unchanged]))};results.append(row);print(row,flush=True)
 if f in [136,307]:
  for i in [2,4]:
   o=selfset(sec(i),q);n=selfset(new_tri[i][:,:3],v)
   sr={'f':f,'mesh':secs[i][0],'before':len(o),'after':len(n)};selfr.append(sr);print(sr,flush=True)
Path('quad_trial/qa.json').write_text(json.dumps({'cross_contact_pairs':pairs,'results':results,'self_intersections':selfr,'mesh_quads':[30000,31080],'note':'Self comparisons count nonadjacent triangles on original versus candidate triangulations; topology altered, no pair identity comparison for skirt.'},indent=2))
scene.frame_set(136);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('quad_trial/Ammamma_Quad_Drape.blend').resolve()),compress=True)
