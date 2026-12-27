"""Export every native evaluated frame of the verified contact motion study,
not motion interpolation in external renderer. Every frame has exact action state."""
import bpy,sys,numpy as np,json
from pathlib import Path
role=sys.argv[sys.argv.index('--')+1];root=Path(__file__).resolve().parents[1];o=root/'output'/role;temp=root/'work'/('motionframes_'+role);temp.mkdir(exist_ok=True)
R=json.load(open(o/'native.json'));P=np.load(o/'native_eval.npz')['p']
arm=next(ob for ob in bpy.data.objects if ob.type=='ARMATURE')
report=json.load(open(o/'motion_frame_contacts.json'));cnt=0
for r in report:
 if r['pass_frames']!=25:continue
 arm.animation_data.action=bpy.data.actions[r['action']]
 for f in range(1,26):
  bpy.context.scene.frame_set(f);bpy.context.view_layer.update();q=P.copy()
  dg=bpy.context.evaluated_depsgraph_get()
  for n,a,v,*_ in R['sections']:
   ob=bpy.data.objects[n].evaluated_get(dg);m=ob.data;p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);q[a:a+v]=p.reshape(-1,3)
  np.save(temp/f'{cnt:04d}.npy',q)
  cnt+=1
print('native motion frames',cnt,flush=True)
