import bpy,numpy as np,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent;s=bpy.context.scene;mode=sys.argv[-1];f=s.frame_end if mode=='S2' else s.frame_start
s.frame_set(f);d=bpy.context.evaluated_depsgraph_get();d.update()
out={'frame':f,'scene':s.name,'objects':{},'camera':s.camera.name}
for o in s.objects:
 if o.name.startswith(('Buttermilk cup','Buttermilk inside cup','Krishna actual','Lakshmi armature')):
  e=o.evaluated_get(d);x={'world_matrix':np.array(e.matrix_world).tolist()}
  if e.type=='ARMATURE':
   x['bone_world']={b.name:np.array(e.matrix_world@b.matrix).tolist() for b in e.pose.bones if b.name in ('FarHand','NearHand','l-hand','r-hand','Head')}
  elif e.type=='MESH':
   vs=[list(e.matrix_world@v.co)for v in e.data.vertices];x['mesh_z_span']=max(v[2]for v in vs)-min(v[2]for v in vs)
  out['objects'][o.name]=x
(p/f'{mode}_Cut_Exact_World.json').write_text(json.dumps(out,indent=2));print('WORLD',mode,out,flush=True)
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=str(p/f'{mode}_Cut_Actual_Native.png')
if s.render.engine=='CYCLES':s.cycles.samples=4;s.cycles.use_denoising=False
s.render.use_sequencer=False
bpy.ops.render.render(write_still=True)
