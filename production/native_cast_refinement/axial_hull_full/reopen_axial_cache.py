import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);out=pathlib.Path(a[1]);s=bpy.context.scene;objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
body=next(o for o in objs if 'connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())or'01 • body and hands'in o.name.lower())
lower=next(o for o in objs if o.get('coherent_role')=='lower')
others=[o for o in objs if o!=lower and any(x in o.name.lower()for x in ['continuous fitted torso','fitted choli/tunic','single continuous shoulder-to-back drape','continuous shoulder and rear fabric','woven continuous sash','fitted cloth belt'])]
arm=next(o for o in s.objects if o.type=='ARMATURE');pelvis=next(b for b in arm.pose.bones if b.name.lower().replace('-','')=='pelvis')
rows=[];prev=None
for fr in range(1,50):
 s.frame_set(fr);bpy.context.view_layer.update();v,f,e=geom(lower);t=tree(v,f);res={o.name:len(t.overlap(tree(q,fs)))for o in [body]+others for q,fs,es in [geom(o)]};res['self']=len(selfpairs(t,[set(p)for p in f]))
 d=np.load(list(folder.glob(f'*_f{fr:03}.npz'))[0])['lower'];err=float(np.linalg.norm(v-d,axis=1).max()*1000);row={'frame':fr,'contacts':res,'reopen_error_mm':err}
 lp=v-np.array(arm.matrix_world@pelvis.head)
 if prev is not None:
  dx=np.linalg.norm(lp-prev,axis=1)*1000;row['prel_jump_p99_mm']=float(np.percentile(dx,99));row['prel_jump_max_mm']=float(dx.max())
 prev=lp;rows.append(row);print(row,flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'actual lower garment only; other garment motion and aesthetic approval remain separate'},indent=2))
