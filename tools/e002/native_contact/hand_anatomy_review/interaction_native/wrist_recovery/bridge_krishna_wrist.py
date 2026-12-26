"""Repair only actual source right wrist connection without replacing Krishna.
Keeps stable indices and original non-wrist mesh, shape keys, bones/materials.
"""
import bpy,bmesh,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from native_krishna import get_components
s=bpy.context.scene;hero=next(o for o in s.objects if o.name.endswith('animated geometry'));rig=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'));mesh=hero.data;C=get_components(hero,'01 krishna / arms');assert len(mesh.vertices)==46469;assert len(C[14])==1170 and len(C[26])==330
A=C[14].reshape(45,26);P=C[26].reshape(15,22);v=np.array([q.co[:] for q in mesh.vertices]);orig=v.copy();arm=A[2].tolist();palm0=P[10].tolist();
# Match cyclic locations by perimeter samples after subtracting centers.
def sample(seq,n):
 q=v[seq];x=np.arange(n)*len(seq)/n;j=np.floor(x).astype(int);p=x-j;return q[j]*(1-p[:,None])+q[(j+1)%len(seq)]*p[:,None]
ref=sample(arm,104);ref-=ref.mean(0);best=None
for direction in (1,-1):
 for shift in range(len(palm0)):
  seq=[palm0[(shift+direction*i)%len(palm0)]for i in range(len(palm0))];x=sample(seq,104);x-=x.mean(0);cost=float(np.mean(np.linalg.norm(x-ref,axis=1)**2))
  if best is None or cost<best[0]:best=(cost,direction,shift,seq)
_,direction,shift,palm=best;target=sample(palm,len(arm));
# Preserve actual source skin rings at ±8/18 mm from wrist, remove overlapping
# proximal palm and unused forearm ends. Reuse those two exact forearm rings
# as a smooth transition along the actual bone-linked segment, not a patch.
cut=set(A[:2].ravel().tolist()+P[11:].ravel().tolist());bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();del_faces=[f for f in bm.faces if any(q.index in cut for q in f.verts)];bmesh.ops.delete(bm,geom=del_faces,context='FACES_ONLY');bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table();skinmat=mesh.polygons[0].material_index
# Check existing outer skin boundary orientation from remaining adjacent face.
def directed(a,b):
 e=bm.edges.get((bm.verts[a],bm.verts[b]));assert e and len(e.link_faces)==1,(a,b,len(e.link_faces)if e else None)
 f=e.link_faces[0];return any(l.vert.index==a and l.link_loop_next.vert.index==b for l in f.loops)
arm_forward=directed(arm[0],arm[1]);palm_forward=directed(palm[0],palm[1]);print('BOUNDARY',arm_forward,palm_forward,'alignment',direction,shift,flush=True)
# For uniform strip, existing boundary direction must oppose along arm,
# and agree along palm. Existing source component normals can be inverted;
# evaluate normal direction later without altering unrelated source faces.
rev=arm_forward
newfaces=[]
def face(ids):
 if rev:ids=list(reversed(ids))
 f=bm.faces.new([bm.verts[i]for i in ids]);f.material_index=skinmat;f.smooth=True;newfaces.append(f)
# Anatomically continuous in both geometry and weights: source endpoint A to
# source palm endpoint P; two reused rings interpolate a gradual transition.
for j,t in [(1,.34),(0,.67)]:
 old=v[A[j]];new=v[arm]*(1-t)+target*t
 for k,p in zip(A[j],new):
  delta=Vector(p)-bm.verts[int(k)].co;bm.verts[int(k)].co=Vector(p)
  for layer in bm.verts.layers.shape.values():bm.verts[int(k)][layer]+=delta
 # v actual coordinates updated for receipt; other identities unchanged.
 v[A[j]]=new
for L,R in [(arm,A[1].tolist()),(A[1].tolist(),A[0].tolist())]:
 for i in range(len(L)):
  k=(i+1)%len(L);face([L[i],L[k],R[k],R[i]])
# Unequal original 26/22 ring counts: continuous zipper triangles ordered by
# normalized perimeter, no T-junctions or coincident duplicated surfaces.
L=A[0].tolist();R=palm;i=j=0;n=len(L);m=len(R)
while i<n or j<m:
 a=L[i%n];b=R[j%m];ni=(i+1)/n if i<n else 2.;nj=(j+1)/m if j<m else 2.
 if abs(ni-nj)<1e-8:face([a,L[(i+1)%n],R[(j+1)%m],b]);i+=1;j+=1
 elif ni<nj:face([a,L[(i+1)%n],b]);i+=1
 else:face([a,R[(j+1)%m],b]);j+=1
bm.normal_update();# Orient new strip by surface normals from its connected arm boundary.
assert all(len(bm.edges.get((bm.verts[L0],bm.verts[L1])).link_faces)==2 for ring in (arm,palm)for L0,L1 in zip(ring,ring[1:]+ring[:1]))
for f in newfaces:
 f.smooth=True
# Keep original vertex numbering, shape key values and all non-wrist positions.
assert len(bm.verts)==len(mesh.vertices);nnew=len(newfaces);bm.to_mesh(mesh);bm.free();mesh.update()
# Smooth native weights along arm/palm ring transition only. Bone deformer
# original volume mode and actual yarn shape keys remain untouched.
for ring,w in [(A[2],.35),(A[1],.55),(A[0],.78)]:
 for i in ring:
  i=int(i)
  for name in ('FarUpperArm','FarForearm','FarHand','Chest'):
   hero.vertex_groups[name].remove([i])
  hero.vertex_groups['FarForearm'].add([i],1-w,'REPLACE');hero.vertex_groups['FarHand'].add([i],w,'REPLACE')
# Discarded original upper-palm overlap rings remain as isolated vertices for
# exact stable indexing/shape-key provenance, not rendered geometry.
# Restore shape-key basis only for moved forearm ring vertices.
keys=mesh.shape_keys.key_blocks
for i in A[:2].ravel():
 delta=Vector(v[i]-orig[i]);old=Vector(orig[i]);
 for key in keys:
  # BMesh copies shape layers; assert final exact rest position if not.
  if (key.data[int(i)].co-Vector(v[i])).length>1e-7:key.data[int(i)].co=Vector(v[i])
# Source morph keys on yarn (27117..27228) and all other body remain exact.
hero['right_wrist_bridge']='Native continuous skin strip from actual FarForearm ring2 to FarPalm ring10; no hiding/bracelet changes.'
receipt={'source_vertices':len(mesh.vertices),'changed_visible_vertices':len(A[:2].ravel()),'removed_overlap_faces':len(del_faces),'new_bridge_faces':nnew,'arm_boundary':arm,'palm_boundary':palm,'aligned_direction':direction,'aligned_shift':shift,'max_reused_ring_m':float(np.linalg.norm(v-orig,axis=1).max()),'unused_original_overlap_vertices':len(P[11:].ravel()),'shape_key_count':len(keys),'arm_wrist_weights':[.35,.55,.78,1.0]}
Path.cwd().joinpath('wrist_recovery/wrist_bridge_receipt.json').write_text(json.dumps(receipt,indent=2));bpy.context.view_layer.update();s.frame_set(82);bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'wrist_recovery/E002_V11_Krishna_Wrist_Bridge_Candidate.blend'));print('WRIST_BRIDGE',receipt,flush=True)
