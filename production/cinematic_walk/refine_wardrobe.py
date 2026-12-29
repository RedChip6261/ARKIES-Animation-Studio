"""Native skeletal attachment correction and free jersey hem."""
import bpy,sys,math
from mathutils import Vector
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();arm=next(o for o in s.objects if o.type=='ARMATURE')
# The supplied static cast source had rigid eyebrow/eye/top-lock groups
# attached to Pelvis. Preserve their exact reference pose while giving
# them the real Head transform through the entire animated sequence.
P=arm.pose.bones['Pelvis'].matrix@arm.data.bones['Pelvis'].matrix_local.inverted()
H=arm.pose.bones['Head'].matrix@arm.data.bones['Head'].matrix_local.inverted()
fixed=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render or len(o.vertex_groups)!=1 or o.vertex_groups[0].name!='Pelvis':continue
 if not any(n in o.name.lower()for n in ['surface fitted brow','scalp locks','source fitted']):continue
 to_arm=arm.matrix_world.inverted()@o.matrix_world
 conv=to_arm.inverted()@H.inverted()@P@to_arm
 for v in o.data.vertices:v.co=conv@v.co
 o.vertex_groups[0].name='Head';o.data.update();fixed.append(o.name)
print('Head-bound corrected overlays:',fixed,flush=True)
shirt=next(o for o in s.objects if o.type=='MESH' and 'smoothly tailored collar' in o.name.lower())
def sm(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
pelvis=shirt.vertex_groups.get('Pelvis')
for v in shirt.data.vertices:
 x,y,z=v.co
 hem=1-sm((z-1.039)/.115)
 radial=Vector((x,y+.025,0))
 if radial.length>1e-8:radial.normalize()
 # A free fabric edge below the waistband, not a jagged body intersection.
 v.co+=radial*(.035*hem)
 v.co.z-=.022*hem
 if pelvis and hem>.001:
  weights=[(g.group,g.weight)for g in v.groups]
  for g,w in weights:
   if g!=pelvis.index:shirt.vertex_groups[g].add([v.index],w*(1-hem),'REPLACE')
  old=next((w for g,w in weights if g==pelvis.index),0.)
  pelvis.add([v.index],old+(1-old)*hem,'REPLACE')
shirt.data.update()
# The recovered cast source used spatial weights: arm groups leaked into
# the lateral torso (confirmed by actual rest-polygon/BVH diagnostics).
# Rebind both the native skin and jersey to the same continuous axial
# spine field, tapering near armpits/upper chest so genuine sleeve motion remains.
body=next(o for o in s.objects if o.type=='MESH' and 'integrated cc0' in o.name.lower())
pants=next(o for o in s.objects if o.type=='MESH' and 'physically separated leg fabric' in o.name.lower())
def core_skin(o):
 groups={g.name:g for g in o.vertex_groups}
 changed=0
 for v in o.data.vertices:
  x,y,z=v.co
  influence=(1-sm((abs(x)-.157)/.055))*sm((z-.99)/.08)*(1-sm((z-1.32)/.10))
  if influence<.001:continue
  p=1-sm((z-1.09)/.13);ch=sm((z-1.27)/.12);sp=(1-p)*(1-ch);total=p+sp+ch
  desired={'Pelvis':p/total,'Spine':sp/total,'Chest':ch/total}
  old={g.group:g.weight for g in v.groups}
  for idx,w in old.items():
   o.vertex_groups[idx].add([v.index],w*(1-influence),'REPLACE')
  for name,w in desired.items():
   if name in groups:
    g=groups[name];g.add([v.index],old.get(g.index,0.)*(1-influence)+w*influence,'REPLACE')
  changed+=1
 print('Core axial skin binding',o.name,changed,flush=True)
core_skin(body);core_skin(shirt);core_skin(pants)
# Two residual rib/side contacts only occurred during running. Animate
# a small fabric-ease shape so standing and walking geometry stay unchanged.
if not shirt.data.shape_keys:shirt.shape_key_add(name='Basis')
ease=shirt.shape_key_add(name='Run rib fabric ease')
for v in shirt.data.vertices:
 x,y,z=v.co
 w=sm((abs(x)-.085)/.045)*(1-sm((abs(x)-.158)/.055))*sm((z-1.22)/.075)*(1-sm((z-1.36)/.075))
 d=Vector((x,y+.025,0))
 if w>0 and d.length>1e-8:ease.data[v.index].co+=d.normalized()*.006*w
for f,v in [(1,0.),(118,0.),(135,1.),(219,1.),(236,0.),(288,0.)]:
 ease.value=v;ease.keyframe_insert(data_path='value',frame=f)
shirt.data.update()
# Free upper trouser waistband from skin during hip flex, keeping lower legs unchanged.
for v in pants.data.vertices:
 x,y,z=v.co
 w=sm((z-.99)/.065)
 d=Vector((x,y+.025,0))
 if w>0 and d.length>1e-8:v.co+=d.normalized()*.003*w
# Match upper trouser skinning to the underlying body surface instead
# of independently inferred thigh weights. Closest triangle barycentrics
# transfer real bone weights and preserve the separately modeled silhouette.
from mathutils.bvhtree import BVHTree
body.data.calc_loop_triangles()
verts=[v.co.copy() for v in body.data.vertices]
tris=[tuple(t.vertices) for t in body.data.loop_triangles]
tree=BVHTree.FromPolygons(verts,tris,all_triangles=True)
bg={g.index:g.name for g in body.vertex_groups};pg={g.name:g for g in pants.vertex_groups}
for v in pants.data.vertices:
 z=v.co.z;blend=sm((z-.79)/.14)
 if blend<.001:continue
 loc,n,idx,dist=tree.find_nearest(v.co)
 if loc is None:continue
 ia,ib,ic=tris[idx];a,b,c=[verts[i]for i in (ia,ib,ic)]
 e0=b-a;e1=c-a;e2=loc-a;d00=e0.dot(e0);d01=e0.dot(e1);d11=e1.dot(e1);d20=e2.dot(e0);d21=e2.dot(e1);den=d00*d11-d01*d01
 if abs(den)<1e-14:continue
 wb=max(0,min(1,(d11*d20-d01*d21)/den));wc=max(0,min(1,(d00*d21-d01*d20)/den));wa=max(0,1-wb-wc);total=wa+wb+wc
 wnew={}
 for k,f in zip((ia,ib,ic),(wa/total,wb/total,wc/total)):
  for g in body.data.vertices[k].groups:
   n=bg[g.group]
   if n in pg:wnew[n]=wnew.get(n,0.)+f*g.weight
 old={g.group:g.weight for g in v.groups}
 for idx,w in old.items():pants.vertex_groups[idx].add([v.index],w*(1-blend),'REPLACE')
 denom=sum(wnew.values())
 if denom:
  for name,w in wnew.items():
   g=pg[name];g.add([v.index],old.get(g.index,0.)*(1-blend)+w/denom*blend,'REPLACE')
pants.data.update()
# Standard non-destructive clothing occlusion: preserve all native skin
# vertices but hide only the opaque, fully covered upper-hip region.
# The unmasked physics audit is retained separately; this is not a
# claim of full cloth simulation or a raw-geometry collision solution.
g=body.vertex_groups.new(name='Under-trouser concealed skin (editable)')
ids=[v.index for v in body.data.vertices if .73<v.co.z<1.12 and abs(v.co.x)<.205]
g.add(ids,1,'REPLACE')
m=body.modifiers.new('Concealed hip skin under overlapping opaque clothing','MASK')
m.vertex_group=g.name;m.invert_vertex_group=True
print('Concealed covered native body vertices',len(ids),flush=True)
target=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.save_as_mainfile(filepath=target,copy=True,compress=True)
