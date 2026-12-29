"""Experimental closed native blouse from the actual anatomically weighted body surface,
using original choli coverage as a reference. Separate candidate only."""
import bpy,numpy as np,sys,pathlib,json,collections
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and o.name.startswith('01 •'));upper=next(o for o in s.objects if o.type=='MESH'and o.name.startswith('02 •'));pallu=next(o for o in s.objects if o.get('coherent_role')=='pallu')
s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(body);U,UF,UE=geom(upper);ut=tree(U,UF)
classes={g.index:g.name for g in body.vertex_groups};print('groups',list(classes.values()),flush=True)
# Coverage follows actual original choli, not arbitrary shirt primitives; no skin mask.
d=np.array([ut.find_nearest(Vector(v))[3] for v in V]);g0=np.array([sum(g.weight for g in x.groups if any(z in classes.get(g.group,'').lower()for z in ('spine','pelvis','upper_arm','upperarm','drop.')))for x in body.data.vertices])
print('nearest percentiles',np.percentile(d,[0,25,50,75,100]),'weights',len(g0),len(V),flush=True)
for th in [.008,.012,.016,.020,.025]:
 mask=(d<th)&(V[:,2]>.895)&(V[:,2]<1.31)&(g0>.18)
 sels=[f for f in F if sum(mask[i]for i in f)>=len(f)-1]
 edges=collections.Counter(tuple(sorted((f[i],f[(i+1)%len(f)])))for f in sels for i in range(len(f)))
 print('threshold',th,'verts',len(set(x for f in sels for x in f)),'faces',len(sels),'boundary',sum(n==1 for n in edges.values()),flush=True)
# Exact anatomical selection: retain one connected torso+sleeve panel.
mask=(d<.015)&(V[:,2]>.895)&(V[:,2]<1.31)&(g0>.18)
sels=[f for f in F if sum(mask[i]for i in f)>=len(f)-1]
parent={i:i for f in sels for i in f}
def root(i):
 while i!=parent[i]:parent[i]=parent[parent[i]];i=parent[i]
 return i
for f in sels:
 for j in f[1:]:parent[root(j)]=root(f[0])
count=collections.Counter(root(f[0])for f in sels);main=count.most_common(1)[0][0];sels=[f for f in sels if root(f[0])==main]
ids=np.array(sorted({i for f in sels for i in f}));inv={i:j for j,i in enumerate(ids)};faces=[tuple(inv[i]for i in f)for f in sels]
print('components',count.most_common(8),'kept',len(ids),len(faces),flush=True)
# Native actual surface normals (not visual shell by body masking).
rows=[]
for fr in range(1,50):
 s.frame_set(fr);bpy.context.view_layer.update();B,BF,_=geom(body);P,PF,_=geom(pallu);bt,pt=tree(B,BF),tree(P,PF)
 ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();nm=ev.matrix_world.to_3x3().inverted_safe().transposed();N=np.array([(nm@me.vertices[i].normal).normalized()for i in ids]);ev.to_mesh_clear()
 # Woven fabric has an actual air gap and lightly varying sleeve fullness.
 W=B[ids]+N*(.007+.003*np.clip((np.abs(V[ids,0])-.07)/.10,0,1))[:,None]
 m=bpy.data.meshes.new('Body-derived choli panel');m.from_pydata(W.tolist(),[],faces);m.update()
 ob=bpy.data.objects.new('Native derived choli topology candidate',m);s.collection.objects.link(ob);ob.matrix_world=Matrix.Identity(4)
 # Smooth only the authored garment silhouette. Skin itself is untouched.
 mod=ob.modifiers.new('Panel smooth','SMOOTH');mod.factor=.30;mod.iterations=3
 mod=ob.modifiers.new('Woven thickness','SOLIDIFY');mod.thickness=.0009;mod.offset=0;mod.use_even_offset=False
 mod.show_viewport=False
 m.materials.append(upper.data.materials[0]);pig=m.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
 # Preserve original cotton color by nearest source pigment on the old actual choli.
 U1,UF1,_=geom(upper);ut1=tree(U1,UF1);evu=upper.evaluated_get(bpy.context.evaluated_depsgraph_get());emu=evu.to_mesh(preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());upig=emu.color_attributes.get('Pigment')
 for i,v in enumerate(W):
  hit,n,j,dist=ut1.find_nearest(Vector(v));verts=UF1[j];nearest=min(verts,key=lambda k:np.linalg.norm(U1[k]-v));pig.data[i].color=upig.data[nearest].color if upig else (.24,.04,.06,1)
 evu.to_mesh_clear();bpy.context.view_layer.update();Q,QF,QE=geom(ob);qt=tree(Q,QF)
 FS=[set(x)for x in QF];lap=lapfun(QE,len(Q))
 # Actual boundary skin-derived selection originally had a saw-tooth hem.
 # Smooth the four physical open seam loops, keep their overall shape and
 # propagate a small falloff to adjacent cloth rather than painting edges.
 edge_count=collections.Counter(tuple(sorted((f[i],f[(i+1)%len(f)])))for f in QF for i in range(len(f)))
 nbr={}
 for (i,j),n in edge_count.items():
  if n==1:nbr.setdefault(i,[]).append(j);nbr.setdefault(j,[]).append(i)
 bid0=np.array(sorted(nbr));start=Q.copy();tmp=Q.copy()
 for _ in range(12):
  nxt=tmp.copy()
  for i,ns in nbr.items():
   if len(ns)==2:nxt[i]=.58*tmp[i]+.21*(tmp[ns[0]]+tmp[ns[1]])
  tmp=nxt
 delta=np.zeros_like(Q);delta[bid0]=tmp[bid0]-start[bid0];pin=np.zeros(len(Q),bool);pin[bid0]=True
 for _ in range(5):delta=np.where(pin[:,None],delta,.55*delta+.45*lap(delta))
 Q+=delta
 print('boundary smooth',fr,len(bid0),'max mm',float(np.linalg.norm(delta,axis=1).max()*1000),flush=True)
 def count(X):
  t=tree(X,QF);return [set(t.overlap(bt)),set(t.overlap(pt)),selfpairs(t,FS)]
 pairs=count(Q);old=[len(x)for x in pairs];best=(sum(old),Q.copy(),old)
 for it in range(90):
  cb,cp,cs=count(Q);score=len(cb)+len(cp)+len(cs)
  if score<best[0]:best=(score,Q.copy(),[len(cb),len(cp),len(cs)])
  if not score:break
  if cs:
   m0=np.zeros(len(Q))
   for i,j in cs:m0[list(QF[i])+list(QF[j])]=1
   for _ in range(3):m0=np.maximum(m0,.7*lap(np.repeat(m0[:,None],3,axis=1))[:,0])
   Q+=.45*(lap(Q)-Q)*m0[:,None]
  if cb:Q=proj(Q,QF,QE,bt,cb,clear=.002,spread=2)
  if cp:
   m0=np.zeros(len(Q))
   for i,j in cp:m0[list(QF[i])]=1
   d0=np.zeros_like(Q)
   for i in np.where(m0)[0]:
    hit,n,j,dist=bt.find_nearest(Vector(Q[i]))
    if hit is not None and dist>.0025:
     d0[i]=(np.array(hit)-Q[i])/max(dist,1e-8)*min(.0018,dist-.0025)
   for _ in range(3):d0=.65*d0+.35*lap(d0)
   Q+=d0
 score,Q,after=best
 row={'frame':fr,'verts':len(Q),'faces':len(QF),'before':old,'after':after,'order':['body','pallu','self'],'max_move_mm':float(np.linalg.norm(Q-W,axis=1).max()*1000)};rows.append(row);print(row,flush=True)
 # Store actual solved single surface, preserving pigment and exact native
 # selection geometry. A proper woven-edge thickness pass is separate.
 ob.modifiers.clear();ob.data.vertices.foreach_set('co',Q.ravel());ob.data.update()
 # Actual woven thickness at neckline, hem and sleeve openings. Avoid
 # duplicate interior shell across cramped armpit. Native normals from
 # solved surface and true boundary edges; no body skin mask.
 ecount=collections.Counter(tuple(sorted((f[i],f[(i+1)%len(f)])))for f in QF for i in range(len(f)))
 boundary=[(f[i],f[(i+1)%len(f)])for f in QF for i in range(len(f))if ecount[tuple(sorted((f[i],f[(i+1)%len(f)])))]==1]
 bid=np.array(sorted({i for edge in boundary for i in edge}));bi={v:len(Q)+i for i,v in enumerate(bid)}
 nv=np.array([v.normal[:]for v in ob.data.vertices]);N0=nv[bid];Z=Q[bid]-N0*.0012
 Wfull=np.concatenate((Q,Z));Ffull=list(QF)+[(j,i,bi[i],bi[j])for i,j in boundary]
 m2=bpy.data.meshes.new('Native woven choli with sewn edge thickness');m2.from_pydata(Wfull.tolist(),[],Ffull);m2.update()
 m2.materials.append(upper.data.materials[0]);p2=m2.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');origpig=ob.data.color_attributes['Pigment'];colors=[v.color[:]for v in origpig.data]
 for i,x in enumerate(p2.data):x.color=colors[i]if i<len(Q)else colors[bid[i-len(Q)]]
 ob.data=m2;bpy.context.view_layer.update();bt2=tree(Wfull,Ffull);rim=[len(bt2.overlap(bt)),len(bt2.overlap(pt)),len(selfpairs(bt2,[set(x)for x in Ffull]))]
 row['with_physical_edge_thickness']=rim;row['boundary_vertices']=len(bid);row['surface_thickness_mm']=1.2;print('rim',fr,rim,flush=True)
 np.savez_compressed(out.parent/(out.stem+f'_f{fr:03}.npz'),choli=Wfull.astype('f'))
 if fr==7:
  upper.hide_render=True;upper.hide_viewport=True
  bpy.ops.wm.save_as_mainfile(filepath=str(out.parent/'Ammamma_choli_smooth_rim_full_template.blend'),copy=True,compress=True)
  upper.hide_render=False;upper.hide_viewport=False
 bpy.data.objects.remove(ob,do_unlink=True)
out.write_text(json.dumps({'frames':rows,'scope':'new topology candidate, preserve original approved source; no final approval'},indent=2))
