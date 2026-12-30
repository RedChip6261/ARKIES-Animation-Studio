import bpy,numpy as np,sys,pathlib,json
s=bpy.context.scene;out=pathlib.Path(sys.argv[-1]);lo=np.repeat(np.inf,3);hi=-lo.copy();rows=[]
for f in range(s.frame_start,s.frame_end+1):
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();p=[]
 for ob in s.objects:
  if ob.type!='MESH' or ob.hide_render or any(x in ob.name.lower()for x in ('floor','ground','backdrop','reference plane','render backdrop','shadow plane','stage platform','world plane','guide plane','reference ruler')):continue
  ev=ob.evaluated_get(dg);me=ev.to_mesh();a=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',a);M=np.array(ev.matrix_world);Q=a.reshape(-1,3)@M[:3,:3].T+M[:3,3];p.append(Q);ev.to_mesh_clear()
 P=np.concatenate(p);l=P.min(0);h=P.max(0);lo=np.minimum(lo,l);hi=np.maximum(hi,h);rows.append({'frame':f,'lo':l.tolist(),'hi':h.tolist()})
out.write_text(' '.join(map(str,[*lo,*hi]))+'\n');out.with_suffix('.json').write_text(json.dumps({'fixed_lo':lo.tolist(),'fixed_hi':hi.tolist(),'actual_frames':rows},indent=2));print(lo,hi)
