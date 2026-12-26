"""Physics-only minor refinements of saved native candidate. Preserve source and report measured checks."""
import bpy,sys,json,numpy as np,math
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import mesh,bvh
from native_krishna import get_components
s=bpy.context.scene;h=next(o for o in s.objects if o.name.endswith('animated geometry'));kr=bpy.data.objects['Krishna actual source native rig'];cup=bpy.data.objects['Buttermilk cup'];milk=bpy.data.objects['Buttermilk inside cup'];s.frame_set(1);bpy.context.view_layer.update()
# Constrain milk plane orientation against world gravity while exact cup location follows grip.
# Derive actual plane normal from mesh vertices (PCA) rather than assuming local plane axis.
mv,mf=mesh(milk);_,_,V=np.linalg.svd(mv-mv.mean(0),full_matrices=False);n=Vector(V[-1]);
if n.z<0:n=-n
q=n.rotation_difference(Vector((0,0,1)))@milk.matrix_world.to_quaternion()
e=bpy.data.objects.new('S3 gravity-level milk orientation',None);s.collection.objects.link(e);e.rotation_mode='QUATERNION';e.rotation_quaternion=q;e.hide_render=True
c=milk.constraints.new('COPY_ROTATION');c.name='S3 gravity-level surface, exact held center';c.target=e;c.owner_space='WORLD';c.target_space='WORLD';c.mix_mode='REPLACE'
# A very small surface-radius reserve accommodates the tilted rim while retaining fluid level.
milk.scale.x*=.985;milk.scale.y*=.985
# Genuine radial deformation on existing two yarn loop components, preserve material and wrist identity.
comp=get_components(h,'01 krishna / arms');shaft=kr.data.bones['FarForearm'];end=np.array(shaft.tail_local);axis=np.array((shaft.tail_local-shaft.head_local).normalized());basis=h.data.shape_keys.key_blocks['Basis'];vv=np.array([v.co[:]for v in basis.data]);ids=np.concatenate(comp[15:17]);k=h.shape_key_add(name='S3 • subtle tightening of existing right wrist loops',from_mix=False);k.slider_min=0;k.slider_max=1
for i in ids:
 d=vv[i]-end;rad=d-axis*np.dot(d,axis);norm=np.linalg.norm(rad)
 if norm>1e-8:k.data[int(i)].co=Vector(vv[i]-rad/norm*.00035)
# Check milk actual plane level and no cup shell triangles at sample frames. Check thread-body overlaps
# against original right arm for each tested candidate maximum contraction, not whole-rig joint seams.
rows=[];pass_thread=True;pass_milk=True
for fr in (1,130,317,470,560,651,808,1130,1200):
 s.frame_set(fr);bpy.context.view_layer.update();cv,cf=mesh(cup);mv,mf=mesh(milk);cb=bvh(cv,cf);mb=bvh(mv,mf);span=float(np.ptp(mv[:,2])*1000);over=len(cb.overlap(mb));M=np.array(cup.matrix_world.inverted());pp=mv@M[:3,:3].T+M[:3,3];rad=np.linalg.norm(pp[:,:2],axis=1);rr=np.interp(pp[:,2],[.006,.012,.018,.04,.069,.086,.094],[.021,.025,.030,.036,.042,.041,.043],left=0,right=0);spill=float(max(0,np.max(rad-rr))*1000);q={'frame':fr,'milk_level_z_span_mm':span,'milk_cup_surface_pairs':over,'outside_verified_inner_profile_mm':spill};pass_milk &=span<.05 and spill<.05
 # Before/after only ring vs right forearm source skin connected piece.
 hv,hf=mesh(h);ringf=hf[np.all(np.isin(hf,ids),axis=1)];skin=comp[14];skinf=hf[np.all(np.isin(hf,skin),axis=1)];orig=len(bvh(hv,ringf).overlap(bvh(hv,skinf)));k.value=1;bpy.context.view_layer.update();hv2,hf2=mesh(h);after=len(bvh(hv2,ringf).overlap(bvh(hv2,skinf)));k.value=0;bpy.context.view_layer.update();q.update({'thread_ring_skin_before':orig,'thread_ring_skin_at_full_contraction':after});pass_thread &=after<=orig;rows.append(q);print('S3_PHYSICS',q,flush=True)
if not pass_milk:milk.constraints.remove(c);bpy.data.objects.remove(e,do_unlink=True);milk.scale.x/=.985;milk.scale.y/=.985
if pass_thread:
 for t,v in [(0,0),(21.0,0),(23.0,.3),(24.8,.9),(26.2,.65),(28.4,.25),(31,0),(46.7,0),(48.9,.35),(49.958,.0)]:k.value=v;k.keyframe_insert('value',frame=min(1200,round(t*24)+1))
else:h.shape_key_remove(k)
(P/'scene3_physics_refinement.json').write_text(json.dumps({'rows':rows,'milk_level_accepted':bool(pass_milk),'actual_ring_contraction_accepted':bool(pass_thread),'ring_contraction_mm':.35,'scope':'9 actual geometry samples only; not a whole scene certification'},indent=2));s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_S3_Kitchen_Physics_Candidate.blend'),compress=True)
print('S3_PHYSICS_SAVED',bool(pass_milk),bool(pass_thread),flush=True)
