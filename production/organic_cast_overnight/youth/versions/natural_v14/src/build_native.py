"""Editable native Blender assets, quad cages, independent armature and measured
surface contact. Run headless production-compatible Blender 4.3.2. Rig tests are
local deformation checks, NOT lip sync or full motion approval."""
import bpy,numpy as np,math,json,sys,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
ROOT=Path(__file__).parent.parent
role=sys.argv[sys.argv.index('--')+1];o=ROOT/'output'/role
r=json.load(open(o/'native.json'));z=np.load(o/'geometry.npz');P=z['p'].astype(np.float32);C=z['c'];T=z['tri'];poly=r['polygons']
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
root=bpy.data.collections.new(role+' | organic candidate NOT approved');scene.collection.children.link(root)
def mat():
 m=bpy.data.materials.new('ARKIES individual painted surface');m.use_nodes=True;n=m.node_tree.nodes;bs=n.get('Principled BSDF');vc=n.new('ShaderNodeVertexColor');vc.layer_name='ARKIES_tint';m.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.68
 return m
ma=mat();sections={}
for k,(name,a,n,offset,count,bone) in enumerate(r['sections']):
 faces=[[i-a for i in f]for f in poly if a<=f[0]<a+n]
 assert all(0<=x<n for f in faces for x in f)
 m=bpy.data.meshes.new(name);m.from_pydata(P[a:a+n].tolist(),[],faces);m.update();ob=bpy.data.objects.new(name,m);root.objects.link(ob);m.materials.append(ma)
 attr=m.color_attributes.new(name='ARKIES_tint',type='FLOAT_COLOR',domain='POINT');rgb=C[a:a+n];linear=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
 attr.data.foreach_set('color',np.column_stack([linear,np.ones(n)]).astype(np.float32).ravel())
 for f in m.polygons:f.use_smooth=True
 ob['source_range']=[a,n];ob['approval']='UNAPPROVED native candidate'
 sections[name]=(ob,a,n,faces)
bodyname=r['sections'][0][0];body=sections[bodyname][0]
bodyp=P[:r['sections'][0][2]].copy();bodyf=sections[bodyname][3]
# anatomical closure and shared face/body mesh
edges=Counter(tuple(sorted((f[i],f[(i+1)%len(f)])))for f in bodyf for i in range(len(f)))
skinbvh=BVHTree.FromPolygons([Vector(v)for v in bodyp],bodyf,all_triangles=False,epsilon=0)
body.data.calc_loop_triangles();bodytri=[tuple(t.vertices)for t in body.data.loop_triangles]
skintri=BVHTree.FromPolygons([Vector(v)for v in bodyp],bodytri,all_triangles=True,epsilon=0)
def body_cloth_triangles(ob):
 m=ob.data;m.calc_loop_triangles();p=np.array([tuple(v.co)for v in m.vertices],np.float32)
 fs=[tuple(t.vertices)for t in m.loop_triangles]
 tree=BVHTree.FromPolygons([Vector(v)for v in p],fs,all_triangles=True,epsilon=0)
 return skintri.overlap(tree),fs
# Body BVH normal is measured actual source. Detect and correct true intersections
# of authored cloth, keeping displacement at the asset level rather than masking.
contact={};principal_cloth_self={}
def garment_self(ob):
 m=ob.data;m.calc_loop_triangles()
 q=np.array([tuple(v.co)for v in m.vertices],np.float32)
 tri=[tuple(x.vertices)for x in m.loop_triangles];sets=[set(x)for x in tri]
 T=BVHTree.FromPolygons([Vector(x)for x in q],tri,all_triangles=True,epsilon=0)
 bad=set();count=0
 for i,j in T.overlap(T):
  if i<j and not sets[i].intersection(sets[j]):
   count+=1;bad.update(tri[i]);bad.update(tri[j])
 return count,bad
def garment_tree(ob,fs):
 q=np.array([tuple(v.co)for v in ob.data.vertices],np.float32)
 return BVHTree.FromPolygons([Vector(v)for v in q],fs,all_triangles=False,epsilon=0)
for name,(ob,a,n,fs) in sections.items():
 if not name.startswith(('Wardrobe','Royal','Envoy','Athlete')):continue
 # decorative trim intentionally embeds in cloth/ornaments but should not go into body.
 oldq=P[a:a+n].copy();q=oldq.copy()
 pre=skinbvh.overlap(garment_tree(ob,fs))
 anch=r.get('cloth_anchors',{}).get(name);self_before,bad0=garment_self(ob) if anch else (0,set())
 min0=1.e9;inside0=0;nearest=[]
 for v in q:
  loc,nor,i,dist=skinbvh.find_nearest(Vector(v))
  # signed projection only near exact source surface. Closed manifold skin winding.
  s=(Vector(v)-loc).dot(nor) if loc is not None else 1
  min0=min(min0,s)
  if s<-.0001:inside0+=1
  nearest.append(s)
 # local body intersections on offset garment shells can be projected to actual
 # closed body surface. Exclude signet ornament where natural overlap is intended.
 if pre and 'signet' not in name:
  for passn in range(3):
   for k,v in enumerate(q):
    loc,no,i,dist=skinbvh.find_nearest(Vector(v));signed=(Vector(v)-loc).dot(no) if loc else 1.
    if signed<.0026 and signed>-.070:
     direction=np.array(no);q[k]+=direction*(.0038-signed)
   # update geometry before actual triangle overlap test
   ob.data.vertices.foreach_set('co',q.astype(np.float32).ravel());ob.data.update()
   post=skinbvh.overlap(garment_tree(ob,fs))
   if not post:break
  # Source geometry persisted so final C++ images can be regenerated from corrected native mesh.
  P[a:a+n]=q
 else:post=pre
 if anch:
  # True source anchor on the original body skin. Local compressed cloth
  # allowance eliminates opposed medial offsets without globally shrinking
  # the designed outer garment. Repeated actual BVH triangle overlap checks.
  base=np.asarray(anch['points'],np.float32);normal=np.asarray(anch['normals'],np.float32)
  assert base.shape==q.shape
  adj=[set()for _ in range(n)]
  for face in fs:
   for ka,kb in zip(face,face[1:]+face[:1]):adj[ka].add(kb);adj[kb].add(ka)
  iterations=[]
  for step in range(18):
   selfcnt,bad=garment_self(ob)
   if selfcnt==0:break
   strength=np.zeros(n,np.float32);ii=np.array(sorted(bad),int);strength[ii]=1
   near=set().union(*(adj[x]for x in bad))-bad
   if near:strength[list(near)]=.29
   # only source-anchored contact patches and immediate topological neighbours
   d0=q-base;length=np.linalg.norm(d0,axis=1)
   scl=np.maximum(.00075/np.maximum(length,1.e-6),1-.58*strength)
   scl=np.minimum(1.,scl)
   new=base+d0*scl[:,None]
   for k in ii:
    loc,no,ix,dd=skinbvh.find_nearest(Vector(new[k]));signed=(Vector(new[k])-loc).dot(no) if loc else .01
    if signed<.0006:new[k]+=np.array(no)*(.00085-signed)
   ob.data.vertices.foreach_set('co',new.astype(np.float32).ravel());ob.data.update()
   pnew=skinbvh.overlap(garment_tree(ob,fs));scnew,_=garment_self(ob)
   # Prefer a strictly better actual intersection score; keep best source
   # state rather than loop indefinitely or hide difficult topology.
   if len(pnew)>len(post)+4 and scnew>=selfcnt:
    ob.data.vertices.foreach_set('co',q.astype(np.float32).ravel());ob.data.update();break
   q=new;post=pnew;iterations.append({'step':step+1,'skin_pairs':len(pnew),'self_triangle_pairs':scnew})
   if scnew==0 and not pnew:break
  finalself,_=garment_self(ob);post=skinbvh.overlap(garment_tree(ob,fs))
  P[a:a+n]=q
  principal_cloth_self[name]={'source_triangle_self_pairs_before':self_before,'native_triangle_self_pairs_after':finalself,'skin_pairs_after':len(post),'iterations':iterations}
 # A coarse fabric chord can cross a curved shoulder even if every vertex
 # is outside the body. Refine actual implicated surface vertices outward,
 # checking the complete triangles instead of trusting signed vertex distance.
 if post and not anch and name.startswith('Wardrobe • continuous shoulder'):
  for step in range(6):
   hit=set()
   for _,fi in post:hit.update(fs[fi])
   new=q.copy()
   for k in hit:
    loc,no,idx,dd=skinbvh.find_nearest(Vector(q[k]))
    if loc is not None:new[k]+=np.array(no)*.0035
   ob.data.vertices.foreach_set('co',new.astype(np.float32).ravel());ob.data.update()
   pp=skinbvh.overlap(garment_tree(ob,fs))
   if len(pp)>len(post):
    ob.data.vertices.foreach_set('co',q.astype(np.float32).ravel());ob.data.update();break
   q=new;post=pp
   if not post:break
  P[a:a+n]=q
 # Exact actual Blender loop-triangle contact check; polygon-BVH internal
 # triangulation can miss a different small concave crotch triangle.
 trihit,tfaces=body_cloth_triangles(ob);trihit_before=len(trihit)
 if trihit and name.startswith('Wardrobe'):
  for rs in range(8):
   if not trihit:break
   normals=defaultdict(list)
   for bi,gi in trihit:
    bv=bodyp[list(bodytri[bi])];no=np.cross(bv[1]-bv[0],bv[2]-bv[0]);no/=max(np.linalg.norm(no),1.e-8)
    for k in tfaces[gi]:normals[k].append(no)
   self0,_=garment_self(ob) if anch else (0,set())
   best=None
   for step in [.0012,.0024,.0036,.0050]:
    new=q.copy()
    for k,ds in normals.items():
     loc,no,idx,dd=skinbvh.find_nearest(Vector(q[k]));direction=np.array(no) if loc is not None else np.mean(ds,axis=0)
     bnorm=np.mean(ds,axis=0)
     if np.dot(direction,bnorm)<0:bnorm=-bnorm
     direction+=bnorm*.65;direction/=max(np.linalg.norm(direction),1.e-8)
     new[k]+=direction*step
    ob.data.vertices.foreach_set('co',new.astype(np.float32).ravel());ob.data.update()
    h,tf=body_cloth_triangles(ob);ss,_=garment_self(ob) if anch else (0,set())
    if ss<=self0 and len(h)<len(trihit) and (best is None or len(h)<len(best[1])):
     best=(new.copy(),h,tf,ss)
     if len(h)==0:break
   if best is None:
    ob.data.vertices.foreach_set('co',q.astype(np.float32).ravel());ob.data.update();break
   q,trihit,tfaces,ss=best
   ob.data.vertices.foreach_set('co',q.astype(np.float32).ravel());ob.data.update()
  P[a:a+n]=q;post=skinbvh.overlap(garment_tree(ob,fs))
  if anch and name in principal_cloth_self:
   ss,_=garment_self(ob);principal_cloth_self[name]['native_triangle_self_pairs_after']=ss;principal_cloth_self[name]['skin_pairs_after']=len(post)
 dist=np.linalg.norm(q-oldq,axis=1)
 contact[name]={'skin_intersections_before':len(pre),'skin_intersections_after':len(post),'body_cloth_triangle_pairs_before':trihit_before,'body_cloth_triangle_pairs_after':len(trihit),'inside_vertices_initial':inside0,'min_signed_initial_m':float(min0),'corrected_vertices':int(sum(dist>1.e-6)),'max_correction_m':float(dist.max(initial=0))}

# Exact layer-aware local fitting of the travelling wrap coat over the
# actual corrected trousers. Native camera ray diagnostics identified a
# visible dark slit as real underlying leg fabric piercing the outer coat.
# Move only implicated outer cloth and its attached hem cord smoothly along
# the radial silhouette; no hidden polygons, camera alteration or painted mark.
if role in ('traveller','attendant'):
 tname='Wardrobe • flared continuous woven tunic';lname='Wardrobe • physically separated leg fabric';ename='Wardrobe • hem woven border'
 ob,a,n,fs=sections[tname];edge,ea,en,efs=sections[ename];leg=sections[lname][0]
 def layertri(x):
  m=x.data;m.calc_loop_triangles();v=np.array([tuple(k.co)for k in m.vertices],np.float32);f=[tuple(k.vertices)for k in m.loop_triangles]
  return v,f,BVHTree.FromPolygons([Vector(k)for k in v],f,all_triangles=True,epsilon=0)
 q,tf,Tcoat=layertri(ob);eq,_,_=layertri(edge);lp,lf,L=layertri(leg);old=q.copy();eold=eq.copy()
 def setmesh(obj,v):obj.data.vertices.foreach_set('co',v.astype(np.float32).ravel());obj.data.update()
 def hitsnow():
  _,f,B=layertri(ob);return B.overlap(L),f
 hits,tf=hitsnow();initial=len(hits);iters=[]
 for ii in range(12):
  if not hits:break
  bad=set()
  for x,y in hits:bad.update(tf[x])
  kd=KDTree(len(bad))
  for ik,k in enumerate(sorted(bad)):kd.insert(Vector(q[k]),ik)
  kd.balance()
  def weights(v):
   out=np.zeros(len(v),np.float32)
   for j,pt in enumerate(v):
    _,_,dist=kd.find(Vector(pt))
    if dist<.030:out[j]=(1.-dist/.030)**2
   return out
  w=weights(q);ew=weights(eq)
  def radial(v):
   d=v.copy();d[:,1]-=q[:,1].mean();d[:,2]=0.;return d/np.maximum(np.linalg.norm(d,axis=1)[:,None],1.e-7)
  dr=radial(q);er=radial(eq);best=None
  for step in [.0020,.0035,.0050,.0080]:
   nq=q+dr*(w*step)[:,None];ne=eq+er*(ew*step)[:,None]
   if np.linalg.norm(nq-old,axis=1).max()>.020:continue
   setmesh(ob,nq);setmesh(edge,ne);h,f=hitsnow();bp,_=body_cloth_triangles(ob);ep,_=body_cloth_triangles(edge);sc,_=garment_self(ob)
   if not(bp or ep or sc)and len(h)<len(hits)and (best is None or len(h)<len(best[2])):
    best=(nq.copy(),ne.copy(),h,f,step)
    if not h:break
  if best is None:setmesh(ob,q);setmesh(edge,eq);break
  q,eq,hits,tf,step=best;setmesh(ob,q);setmesh(edge,eq)
  iters.append({'step':ii+1,'radial_allowance_m':step,'remaining_pairs':len(hits)})
 P[a:a+n]=q;P[ea:ea+en]=eq
 proof={'role':role,'layer_pair':'actual outer tunic vs actual underlying leg fabric','before':initial,'after':len(hits),'max_coat_displacement_m':float(np.linalg.norm(q-old,axis=1).max()),'max_edge_displacement_m':float(np.linalg.norm(eq-eold,axis=1).max()),'iterations':iters,'scope':'neutral actual layer fit only, final pose/readback/visible validation required'}
 (o/'tunic_leg_fit_qa.json').write_text(json.dumps(proof,indent=2));print('TUNIC LAYER FIT',proof,flush=True)

# Experimental native source fitting of a continuous shoulder textile over
# actual corrected shirt/tunic/leg geometry, not merely the original envelope.
# All outer textile geometry including its edge cords moves with a smooth
# spatial field; no intersecting triangles are deleted or hidden.
drape_layer_result=None
layer_names=['Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic']
drape_name='Wardrobe • continuous shoulder and rear fabric'
if drape_name in sections:
 ob,a,n,fs=sections[drape_name]
 q=np.array([tuple(v.co)for v in ob.data.vertices],np.float32);oldq=q.copy()
 def tridata(ob):
  m=ob.data;m.calc_loop_triangles();p=np.array([tuple(v.co)for v in m.vertices],np.float32);f=[tuple(t.vertices)for t in m.loop_triangles]
  return p,f,BVHTree.FromPolygons([Vector(v)for v in p],f,all_triangles=True,epsilon=0)
 layers={name:tridata(sections[name][0]) for name in layer_names}
 waist=r['garment']['waist']
 def overlaps(filter_visible=True):
  p,f,T=tridata(ob)
  allp={name:T.overlap(x[2])for name,x in layers.items()}
  if not filter_visible:return allp,f
  # Lower textile ends are deliberately tucked beneath the waist binding;
  # do not pull them out to make an artificial floating flap. Measure raw
  # tuck contacts separately, and solve shoulder/chest layer crossing only.
  fc=np.array([p[list(x)].mean(0)[2] for x in f])
  return {name:[(i,j)for i,j in v if fc[i]>waist+.075]for name,v in allp.items()},f
 def count(h):return sum(len(x)for x in h.values())
 def setq(q):ob.data.vertices.foreach_set('co',q.astype(np.float32).ravel());ob.data.update()
 hits,tf=overlaps();initial={k:len(v)for k,v in hits.items()};initial_raw={k:len(v)for k,v in overlaps(False)[0].items()};iters=[]
 for passn in range(14):
  if not count(hits):break
  contactverts=set()
  for pair in hits.values():
   for i,j in pair:contactverts.update(tf[i])
  # Smooth spatial patch covers drape and its attached edge cords together.
  kd=KDTree(len(q))
  for i,v in enumerate(q):kd.insert(Vector(v),i)
  kd.balance()
  weight=np.zeros(len(q),np.float32)
  for i in contactverts:
   for _,k,distance in kd.find_range(Vector(q[i]),.021):
    strength=(1.-distance/.021)**2;weight[k]=max(weight[k],strength) if q[k,2]>waist+.04 else 0
  # Outward anatomical direction with more vertical support across the outer
  # shoulder; front/back folds move along the physical cloth surface.
  normals=np.zeros_like(q)
  shoulder=r['garment']['shoulder'];waist=r['garment']['waist']
  for k in np.where(weight>0)[0]:
   loc,no,ix,dist=skinbvh.find_nearest(Vector(q[k]));d=np.array(no)
   toback=1 if q[k,1]>.008 else -1
   shoulderfactor=np.clip((q[k,2]-shoulder+.080)/.08,0,1)
   axis=np.array([0.,toback*(1.-.85*shoulderfactor),shoulderfactor])
   d=d*.6+axis*.4;d/=max(np.linalg.norm(d),1.e-9);normals[k]=d
  best=None
  for step in [.003,.005,.008,.012]:
   new=q+normals*(weight*step)[:,None]
   setq(new);h,f=overlaps();bodyhit,_=body_cloth_triangles(ob)
   if not bodyhit and count(h)<count(hits) and (best is None or count(h)<count(best[1])):
    best=(new.copy(),h,f,step)
    if not count(h):break
  if best is None:
   setq(q);break
  q,hits,tf,step=best;setq(q)
  iters.append({'step':passn+1,'clearance_step_m':step,'remaining':{k:len(v)for k,v in hits.items()}})
 maxdelta=float(np.linalg.norm(q-oldq,axis=1).max())
 P[a:a+n]=q
 drape_layer_result={'before':initial,'after':{k:len(v)for k,v in hits.items()},'raw_before':initial_raw,'raw_after':{k:len(v)for k,v in overlaps(False)[0].items()},'passes':iters,'max_displacement_m':maxdelta,'scope':'actual static shoulder/chest principal layer crossing above waist+7.5cm; raw intentionally tucked waist contacts retained and exposed for review; motion still requires validation'}
 (o/'drape_layer_fit_qa.json').write_text(json.dumps(drape_layer_result,indent=2))
 print('DRAPE LAYER FIT',drape_layer_result,flush=True)

# actual independent armature joints sourced from CC0 actor-specific helpers.
J={k:np.asarray(v,float)for k,v in r['joints'].items()}
height=r['design']['height'];j=lambda x:Vector(J[x])
armd=bpy.data.armatures.new(role+' independent skeleton');arm=bpy.data.objects.new(role+' | articulated rig',armd);root.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
B=[]
def bone(n,a,b,parent=None):
 a=Vector(a);b=Vector(b)
 if (b-a).length<.001:return
 x=armd.edit_bones.new(n);x.head=a;x.tail=b
 if parent and parent in armd.edit_bones:x.parent=armd.edit_bones[parent]
 B.append((n,np.array(a),np.array(b)))
pel=j('joint-pelvis');neck=j('joint-neck');head=j('joint-head')
s1=pel.lerp(neck,.28);s2=pel.lerp(neck,.61);s3=neck
bone('Pelvis',pel-Vector((0,0,.045)),s1);bone('Spine',s1,s2,'Pelvis');bone('Chest',s2,s3,'Spine');bone('Neck',neck,head,'Chest');bone('Head',head,Vector((0,head.y,height)),'Neck')
for side in ['l','r']:
 pre=side.upper();sh=j('joint-'+side+'-shoulder');el=j('joint-'+side+'-elbow');wr=j('joint-'+side+'-hand');ha=j('joint-'+side+'-hand-2');hi=j('joint-'+side+'-upper-leg');kn=j('joint-'+side+'-knee');an=j('joint-'+side+'-ankle')
 bone(pre+'Shoulder',neck,sh,'Chest');bone(pre+'UpperArm',sh,el,pre+'Shoulder');bone(pre+'Forearm',el,wr,pre+'UpperArm');bone(pre+'Hand',wr,ha,pre+'Forearm')
 for digit in range(1,6):
  for seg in range(1,4):
   a='joint-'+side+f'-finger-{digit}-{seg}';b='joint-'+side+f'-finger-{digit}-{seg+1}'
   if a in J and b in J:bone(f'{pre}Finger{digit}_{seg}',j(a),j(b),pre+'Hand' if seg==1 else f'{pre}Finger{digit}_{seg-1}')
 bone(pre+'Thigh',hi,kn,'Pelvis');bone(pre+'Shin',kn,an,pre+'Thigh')
 f='joint-'+side+'-foot-2';bone(pre+'Foot',an,j(f) if f in J else an+Vector((0,-.11,-.02)),pre+'Shin')
bpy.ops.object.mode_set(mode='OBJECT')
names=[x[0]for x in B];headcut=float(r['neck_plane'])
def weights_for(q,body=False,restrict=None):
 q=np.asarray(q,float);dist=[]
 for name,a,b in B:
  d=b-a;t=np.clip(((q-a)@d)/np.dot(d,d),0,1);dd=np.linalg.norm(q-(a+t[:,None]*d),axis=1)
  # regional costs discourage opposite-side influence, torso-to-fingers
  if name.startswith('L') and name not in ['Leg']:dd+=(q[:,0]<-.012)*.20
  if name.startswith('R'):dd+=(q[:,0]>.012)*.20
  if 'Finger' in name:dd+=(q[:,2]>neck.z-.03)*.2
  dist.append(dd)
 dist=np.asarray(dist).T
 if restrict:
  for i,n in enumerate(names):
   if not restrict(n):dist[:,i]+=2.
 nearest=dist.argmin(1);w=np.zeros_like(dist)
 for i,jj in enumerate(nearest):
  n=names[jj];d=dist[i].copy()
  if 'Finger' in n:
   side=n[0];digit=n.split('_')[0];allow=[k for k,nn in enumerate(names) if nn.startswith(digit+'_') or nn==side+'Hand']
  elif n.endswith(('Hand','Forearm','UpperArm','Shoulder')):
   side=n[0];allow=[k for k,nn in enumerate(names) if nn in [side+'Hand',side+'UpperArm',side+'Forearm',side+'Shoulder','Chest'] or (n.endswith('Hand') and nn.startswith(side+'Finger') and nn.endswith('_1'))]
  elif n.startswith(('L','R')) and n.endswith(('Thigh','Shin','Foot')):
   side=n[0];allow=[k for k,nn in enumerate(names) if nn in [side+'Thigh',side+'Shin',side+'Foot','Pelvis']]
  else:allow=[k for k,nn in enumerate(names) if nn in ['Pelvis','Spine','Chest','Neck','Head','LShoulder','RShoulder']]
  if restrict:allow=[k for k in allow if restrict(names[k])] or [jj]
  ii=sorted(allow,key=lambda k:d[k])[:4]
  sigma=.005 if 'Finger' in n else .017
  val=(d[ii]+sigma)**-4;val/=val.sum();w[i,ii]=val
  if body and q[i,2]>headcut+.024:
   # all original face/head forms move rigidly with primary Head bone
   w[i,:]=0;w[i,names.index('Head')]=1
  elif body and q[i,2]>headcut-.018:
   t=np.clip((q[i,2]-(headcut-.018))/.042,0,1)
   w[i,:]*=(1-t);w[i,names.index('Head')]+=t
 return w
W=weights_for(bodyp,True)
# Smooth actual topological neighbours, never nearest spatial unrelated surfaces.
# This corrects abrupt weight discontinuity near elbow/wrist/finger creases.
# Conserve normalized weights and head rigid identity.
ei=np.array(list(edges),np.int32);src=np.r_[ei[:,0],ei[:,1]];dst=np.r_[ei[:,1],ei[:,0]]
degree=np.bincount(src,minlength=len(bodyp)).clip(1)
mask=np.flatnonzero(bodyp[:,2]<headcut+.024)
originalW=W.copy()
for itr in range(8):
 avg=np.zeros_like(W);np.add.at(avg,src,W[dst]);avg/=degree[:,None]
 W[mask]=.48*W[mask]+.52*avg[mask]
 # No influence on opposite fingers/limbs; adjacency only affects true joined skin.
 W[bodyp[:,2]>headcut+.024]=originalW[bodyp[:,2]>headcut+.024]
 W/=W.sum(1)[:,None]

def attach(ob,w):
 groups=[ob.vertex_groups.new(name=n)for n in names]
 for i,row in enumerate(w):
  for k in np.where(row>1e-6)[0]:groups[k].add([i],float(row[k]),'REPLACE')
 mod=ob.modifiers.new('Independent normalized skinning','ARMATURE');mod.object=arm;mod.use_deform_preserve_volume=True;ob.parent=arm
 return groups
attach(body,W)
def transfer(q,restrict=None):
 ww=np.zeros((len(q),len(names)),float);allowed=np.ones(len(names),bool) if restrict is None else np.array([restrict(n)for n in names],bool)
 for i,x in enumerate(q):
  loc,no,fi,dist=skinbvh.find_nearest(Vector(x))
  ids=np.asarray(bodyf[fi],int) if fi is not None else None
  if ids is not None:
   ds=np.linalg.norm(bodyp[ids]-np.asarray(loc),axis=1);coef=(ds+.0015)**-2;coef/=coef.sum()
   row=coef@W[ids];row[~allowed]=0
   ss=row.sum()
   if ss>1.e-7:ww[i]=row/ss;continue
  ww[i]=weights_for(np.asarray([x]),restrict=restrict)[0]
 return ww
for name,(ob,a,n,fs) in sections.items():
 if ob==body:continue
 q=P[a:a+n]
 if name.startswith(('Face','Hair')):
  ww=np.zeros((n,len(names)));ww[:,names.index('Head')]=1
 elif 'signet' in name and 'RFinger2_1' in names:
  ww=np.zeros((n,len(names)));ww[:,names.index('RFinger2_1')]=1
 elif any(x in name for x in ['belt','seal clasp','tied waist sash']):
  ww=np.zeros((n,len(names)));ww[:,names.index('Pelvis')]=1
 elif any(x in name for x in ['flared','hem woven','leg fabric']):
  ww=transfer(q,restrict=lambda n:n in ['Pelvis','Spine','Chest','LThigh','RThigh','LShin','RShin','LFoot','RFoot'])
 else:ww=transfer(q)
 attach(ob,ww)
# editable body/head, independent per-view and per-bone; expression shape keys
# on the closed mouth are still not a phoneme/lip-sync solution.
for name,(ob,a,n,fs) in sections.items():
 if 'Face • eye' in name:
  ob.shape_key_add(name='Basis',from_mix=False);key=ob.shape_key_add(name='Blink study',from_mix=False)
  pp=P[a:a+n];eye_z=float(r['neck_plane'])+.532*(height-float(r['neck_plane']))
  mask=np.abs(pp[:,2]-eye_z)<.014
  for i in np.where(mask)[0]:
   key.data[i].co.z=eye_z+.07*(pp[i,2]-eye_z)
  key.slider_min=0;key.slider_max=1
# Scene evaluation of original, simple targeted pose and neutral restore.
def evalpts(obj):
 dg=bpy.context.evaluated_depsgraph_get();eo=obj.evaluated_get(dg);pp=np.empty(len(eo.data.vertices)*3,dtype=np.float32);eo.data.vertices.foreach_get('co',pp);return pp.reshape(-1,3)
bpy.context.view_layer.update()
rest=evalpts(body);resterr=float(np.max(np.abs(rest-bodyp)))
tests=[]
pose_packet=None
def pose_contacts():
 dp=evalpts(body);B=BVHTree.FromPolygons([Vector(x)for x in dp],bodyf,all_triangles=False,epsilon=0)
 result={}
 for name,(ob,a,n,fs) in sections.items():
  if not name.startswith(('Wardrobe','Royal','Envoy','Athlete')):continue
  q=evalpts(ob);tree=BVHTree.FromPolygons([Vector(x)for x in q],fs,all_triangles=False,epsilon=0)
  count=len(B.overlap(tree));result[name]=count
 return result
for n,deg,axis in [('RFinger2_2',23,0),('LFinger3_2',22,0),('RForearm',17,0),('LUpperArm',13,2),('RForearm',-12,0)]:
 if n not in arm.pose.bones:continue
 pb=arm.pose.bones[n];pb.rotation_mode='XYZ';pb.rotation_euler[axis]=math.radians(deg);bpy.context.view_layer.update()
 now=evalpts(body);delta=np.linalg.norm(now-rest,axis=1);direct=W[:,names.index(n)]>.20
 tests.append(dict(bone=n,degrees=deg,affected=int((delta>.0002).sum()),direct_vertices=int(direct.sum()),max_mm=float(delta.max()*1000),direct_max_mm=float(delta[direct].max(initial=0)*1000),opposite_drift_mm=float(delta[(bodyp[:,0]>0.018 if n.startswith('R') else bodyp[:,0]<-.018)].max(initial=0)*1000),body_clothing_contacts=pose_contacts()))
 if n=='RFinger2_2':
  pose_packet=P.copy()
  for name,(ob,a,count,fs) in sections.items():pose_packet[a:a+count]=evalpts(ob)
 pb.rotation_euler[axis]=0;bpy.context.view_layer.update()
neutralerr=float(np.max(np.abs(evalpts(body)-rest)))
# ensure actual final native geometry / C++ render packet match at neutral
for name,(ob,a,n,fs) in sections.items():
 p=evalpts(ob)
 assert p.shape==(n,3)
 P[a:a+n]=p
np.savez_compressed(o/'native_eval.npz',p=P.astype(np.float32),tri=T,c=C)
if pose_packet is not None:np.savez_compressed(o/'finger_pose_eval.npz',p=pose_packet.astype(np.float32),tri=T,c=C)
# actual Blender camera rig for use, no animation rendered during body sculpt.
scene.camera=None
bpy.ops.object.camera_add(location=(2.5,-4,height*.55))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,height*.52))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=height*1.20;scene.camera=cam
scene.render.resolution_x=800;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.display.shading.light='STUDIO';scene.display.shading.color_type='VERTEX';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene['review']='Character candidate. No user approval. Full dynamic cloth, body acting, facial phonemes unverified.'
arm.show_in_front=True
# maintain original main file and preserve separate model assets.
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=body;body.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_candidate.blend')),compress=True)
parent=list(range(len(bodyp)))
def find(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
for a,b in edges:
 a=find(a);b=find(b)
 if a!=b:parent[b]=a
body_components=len({find(i)for i in range(len(parent))})
report=dict(role=role,body_connected_components=body_components,integrated_body_vertices=len(bodyp),integrated_body_polygons=len(bodyf),body_boundary_edges=int(sum(v==1 for v in edges.values())),body_nonmanifold_edges=int(sum(v!=2 for v in edges.values())),body_quad_ratio=sum(len(f)==4 for f in bodyf)/len(bodyf),body_geometry='Measured edge graph components; all neck vertices bridged by shared indices.',bone_count=len(names),finger_bones=sum('Finger' in n for n in names),nonzero_weight_vertices=int((W.sum(1)>0).sum()),max_normalization_error=float(np.max(np.abs(W.sum(1)-1))),neutral_rest_error_m=resterr,neutral_restore_error_m=neutralerr,pose_tests=tests,contact=contact,principal_cloth_self=principal_cloth_self,remaining_body_contact_pairs=sum(x['skin_intersections_after']for x in contact.values()),remaining_body_cloth_triangle_pairs=sum(x['body_cloth_triangle_pairs_after']for x in contact.values()),native_eval_SHA=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest(),limitations=['Native skin/cloth contact at rest and targeted bone deflection only. Actual five targeted arm/finger-pose body contact checks measured; full locomotion/seated cloth/collision and expression visemes remain unverified.','Face blink study is a preliminary shape key, not a full facial rig.','Still aesthetic pending user review.'])
(o/'native_qa.json').write_text(json.dumps(report,indent=2))
print('NATIVE',role,report['bone_count'],report['body_boundary_edges'],report['remaining_body_contact_pairs'],report['neutral_restore_error_m'],flush=True)
