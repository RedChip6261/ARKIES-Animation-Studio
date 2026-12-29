"""Reopen actual animated garment and accessory meshes; count all evaluated
surface contacts and pose delta versus stored native solver snapshots."""
import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);out=pathlib.Path(a[1]);s=bpy.context.scene
body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower())
find=lambda key:next(o for o in s.objects if 'coherent animated native mesh'in o.name.lower()and key in o.name.lower())
objs={'choli':find('fitted choli/tunic'),'sari':find('connected native woven'),'strap':find('hip scroll case strap')}
objs['case']=next(o for o in s.objects if 'coherent animated native mesh'in o.name.lower()and 'hip scroll case'in o.name.lower()and 'strap'not in o.name.lower())
rows=[];prev=None
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,BE=geom(body);bt=tree(B,BF)
 frame={k:geom(o)for k,o in objs.items()};trees={k:tree(v,faces)for k,(v,faces,e)in frame.items()}
 with np.load(list(folder.rglob(f'*_f{f:03}.npz'))[0])as d:
  det={k:float(np.linalg.norm(v-d[k],axis=1).max()*1000)for k,(v,fs,e) in frame.items()}
 U,UF,_=frame['choli'];S,SF,_=frame['sari'];ut=trees['choli'];st=trees['sari']
 row={'frame':f,'exact_reopen_error_mm':det,'choli_body':len(ut.overlap(bt)),'sari_body':len(st.overlap(bt)),'sari_choli':len(st.overlap(ut)),'sari_self':len(selfpairs(st,[set(x)for x in SF])),'choli_self':len(selfpairs(ut,[set(x)for x in UF])),'case_sari':len(trees['case'].overlap(st)),'strap_sari':len(trees['strap'].overlap(st)),'case_body':len(trees['case'].overlap(bt)),'strap_body':len(trees['strap'].overlap(bt))}
 pelvis=next(o for o in s.objects if o.type=='ARMATURE').pose.bones['pelvis'].head
 local=S-np.array(pelvis)
 if prev is not None:
  jump=np.linalg.norm(local-prev,axis=1)*1000;row['native_pelvis_relative_frame_jump_mm_p99']=float(np.percentile(jump,99));row['native_pelvis_relative_frame_jump_mm_max']=float(jump.max())
 prev=local;rows.append(row);print(row,flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'reopened 49 native evaluated poses; not artistic approval'},indent=2))
