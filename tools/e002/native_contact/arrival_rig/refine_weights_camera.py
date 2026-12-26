import bpy,numpy as np,sys,json,pathlib
from mathutils import Vector
sys.path.insert(0,'/workspace/scratch/06e52428a14f/anatomy2/motion')
from native_krishna import get_components,smooth
OUT=pathlib.Path(__file__).parent
s=bpy.context.scene;h=bpy.data.objects['E002 / 008 • animated geometry'];r=bpy.data.objects['Krishna actual source native rig']
v=np.array([p.co[:] for p in h.data.vertices]);co=get_components(h,'01 krishna / costume')
# Preserve exact original chest contribution in each rebound vertex, so no source seated seam drift.
old_names={g.index:g.name for g in h.vertex_groups}
vg={g.name:g for g in h.vertex_groups if g.name in r.data.bones}
changes={}
for c in [*co[:16],co[26],co[27]]:
 for i in c:
  i=int(i);z=v[i,2];wc=smooth(.64,.86,z)
  if wc>1e-8:
   w={old_names[g.group]:g.weight for g in h.data.vertices[i].groups if old_names[g.group] in vg}
   total=sum(w.values());w={n:(wt/total)*(1-wc) for n,wt in w.items()};w['Chest']=w.get('Chest',0)+wc
   changes[i]=w
for vg0 in vg.values():vg0.remove(list(changes))
batches={}
for i,w in changes.items():
 for n,val in w.items():
  if val>1e-7:batches.setdefault((n,round(val,6)),[]).append(i)
for (n,val),ids in batches.items():vg[n].add(ids,val,'REPLACE')
# Remove old close-up camera key and establish a full-body editorial wide.
cam=s.camera
cam.animation_data_clear();cam.data.animation_data_clear()
cam.location=Vector((-.58,-3.55,1.48));cam.rotation_euler=(Vector((-.12,-.12,.88))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=34
s.render.resolution_x=240;s.render.resolution_y=426;s.render.resolution_percentage=100
if s.render.engine=='CYCLES':s.cycles.samples=4
s.frame_set(36);bpy.context.view_layer.update()
def evv(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();a=np.array([ev.matrix_world@p.co for p in m.vertices]);ev.to_mesh_clear();return a
end=evv(h);np.save(OUT/'arrival_refined_final_positions.npy',end)
s['arrival_qa_note']='Exact source upper-body preserved. Full-body near-step sit, 36 frames native 24. Strict inherited dhoti self/contact gate unresolved. REVIEW ONLY.'
s['source_cut_note']='Frame36 matches inherited seated pose; cut into canonical opener f1 (global f37), not full episode.'
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'E002_Krishna_Arrival_Step_Sit_V2_REVIEW.blend'))
print('preserved chest-weight vertices',len(changes),flush=True)
for f in (1,18,36):
 s.frame_set(f);s.render.filepath=str(OUT/f'arrival_v2_{f:02d}.png');bpy.ops.render.render(write_still=True)
