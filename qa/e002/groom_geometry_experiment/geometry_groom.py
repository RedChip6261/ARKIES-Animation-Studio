"""Editable geometry groom refinement projected onto actual existing swept-lock
and scalp surfaces. Exact combined source lineage. Original scalp, face, rig,
garments, expressions and animation preserved; add tactile tapered hair curves."""
import bpy, math, random, pathlib, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(__file__).parent
col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
panel=bpy.data.objects['Lakshmi organic swept lock panels'];scalp=bpy.data.objects['smooth swept silver scalp'];body=next(o for o in col.objects if o.name.startswith('Lakshmi unique'))
# Both meshes are authored in actor rest coordinates. Ray project each actual
# longitudinal path against both surfaces so strands don't disappear under cap.
def bvh(o):return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
surfaces=[bvh(panel),bvh(scalp)];skin=bvh(body)
m=panel.data;adj=[[] for _ in m.vertices]
for e in m.edges:
 a,b=e.vertices;adj[a].append(b);adj[b].append(a)
seen=set();parts=[]
for i in range(len(adj)):
 if i in seen:continue
 s=[i];seen.add(i);p=[]
 while s:
  k=s.pop();p.append(k)
  for q in adj[k]:
   if q not in seen:seen.add(q);s.append(q)
 parts.append(sorted(p))
rng=random.Random(48192);curve=bpy.data.curves.new('Lakshmi directional sculpted silver flyaway locks','CURVE');curve.dimensions='3D';curve.resolution_u=2;curve.bevel_depth=.00108;curve.bevel_resolution=2;curve.use_fill_caps=True
ob=bpy.data.objects.new(curve.name,curve);col.objects.link(ob);ob.parent=panel.parent;ob.parent_type=panel.parent_type;ob.parent_bone=panel.parent_bone;ob.matrix_parent_inverse=panel.matrix_parent_inverse.copy();ob.matrix_basis=panel.matrix_basis.copy()
for i,shade in enumerate((.075,.10,.13,.17,.21,.27)):
 ma=bpy.data.materials.new('Lakshmi sculpted silver filament tone %d'%i);ma.diffuse_color=(shade,shade*.98,shade*.93,1);ma.use_nodes=True;bs=ma.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=ma.diffuse_color;bs.inputs['Roughness'].default_value=.80;bs.inputs['Specular IOR Level'].default_value=.13;curve.materials.append(ma)
center=Vector((0,-.027,1.443))
def surface(p,t):
 # Bun strands are guided by existing bun locks and not pulled back onto scalp.
 if p.y>.036 and p.z<1.42:return p.copy(),(p-Vector((0,.048,1.374))).normalized()
 r=p-center
 if r.length<.00001:return p.copy(),Vector((0,0,1))
 n=r.normalized();hits=[]
 for bv in surfaces:
  loc,nn,index,dist=bv.ray_cast(center+n*.30,-n,.33)
  if loc is not None and (loc-p).length<.025:hits.append((loc,nn,dist))
 if hits:
  q,nn,_=min(hits,key=lambda h:h[2])
  if nn.dot(n)<0:nn=-nn
  return q,nn.normalized()
 return p.copy(),n
def add_path(coords,rads,mat):
 sp=curve.splines.new('POLY');sp.points.add(len(coords)-1);sp.material_index=mat
 for i,(pt,v) in enumerate(zip(sp.points,coords)):
  pt.co=(*v,1);pt.radius=rads[i]
paths=0;crossings=0
for k,part in enumerate(parts):
 if len(part)%7:continue
 rows=len(part)//7
 # Stagger widths, offset and crest along each of the actual shell lanes.
 # Curves are sculpted actual geometry, not texture lines.
 for j in range(5):
  base_u=(j+.5)/5*6;phase=rng.uniform(0,6.28);lift_bias=rng.uniform(.0005,.0017);weight=rng.uniform(.72,1.25);coords=[];radii=[]
  for i in range(rows):
   t=i/(rows-1);u=max(.10,min(5.9,base_u+.16*math.sin(t*5.7+phase)*math.sin(math.pi*t)))
   ix=int(u);q=m.vertices[part[i*7+ix]].co.lerp(m.vertices[part[i*7+ix+1]].co,u-ix)
   p,n=surface(q,t)
   lift=(.00012+lift_bias*math.sin(math.pi*t)**.28)
   # Taper roots into the existing natural part and the ends into the bun.
   p+=n*lift
   # Guard against hairline visible skin intrusion; existing scalp can remain
   # overlapped intentionally, but new visible filaments must not cross face.
   hit,sn,_,dist=skin.find_nearest(p)
   if hit is not None and sn.dot(p-hit)<0 and dist<.003:
    p=hit+sn*.0013;crossings+=1
   coords.append(p);radii.append(weight*(.12+.88*math.sin(math.pi*t)**.22))
  add_path(coords,radii,(j+k*3)%6);paths+=1
# Short, finely tapered irregular hairline strands growing out from the
# swept roots near the forehead. The rest skin BVH bounds silhouette contact.
for k in range(18):
 side=-1 if k<9 else 1;u=(k%9+.5)/9
 x=side*(.012+.051*u);z=1.489-.030*u**1.45
 root=Vector((x,-.11,z+.010));root,n=surface(root,0)
 if abs(root.x)>.083 or root.z<1.435:continue
 points=[];rads=[]
 for j in range(12):
  t=j/11;p=root+Vector((side*.012*t,-.0015*math.sin(math.pi*t),-.006*t+.002*math.sin(math.pi*t)))+n*.0008
  hit,sn,_,dist=skin.find_nearest(p)
  if hit is not None and sn.dot(p-hit)<0:p=hit+sn*.0005
  points.append(p);rads.append(.56*(1-t)**.45+.03)
 add_path(points,rads,k%5);paths+=1
# The original material candidate's grading is isolated to the actor and all
# originals remain editable. This added geometry follows the actual rig.
bpy.context.scene['Ammamma editable groom recovery']='Geometry candidate only; not artist-approved'
(D/'groom_geometry_qa.json').write_text(json.dumps({'source_sha256':'bbca7817e31926f24d36e8b524d0f9687edb463f9d6ef4b5cbe30293f986ffba','candidate_parent_sha256':'04ef6c7b98d0b8851454eb0f5402219fb56f3f26a38a9673df36583da182857c','editable_curve_splines':paths,'skin_guard_points':crossings,'new_object':ob.name,'original_scalp_rig_and_animation_unchanged':True,'artistic_pass':False},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(D/'E002_Ammamma_Geometry_Groom_Candidate.blend'),compress=True)
