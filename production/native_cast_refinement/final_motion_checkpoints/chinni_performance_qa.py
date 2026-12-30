import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if 'continuous organic'in o.name);h=arm.pose.bones['head'];eyes=[o for o in s.objects if 'glossy eye'in o.name];out=pathlib.Path(sys.argv[-1]);rows=[]
s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(body);foot=np.flatnonzero(V[:,2]<.007);base=V[foot]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(body);t=tree(V,F);n=len(selfpairs(t,[set(x)for x in F]));d=np.linalg.norm(V[foot]-base,axis=1).max()*1000
 M=np.array((arm.matrix_world@h.matrix).inverted());eye=[]
 for o in eyes:
  X=geom(o)[0];Q=X@M[:3,:3].T+M[:3,3];eye.append({'blink':float(o.data.shape_keys.key_blocks['blink'].value),'height_mm':float(np.ptp(Q[:5544,1])*1000)})
 rows.append({'frame':f,'body_self':n,'foot_drift_mm':float(d),'eyes':eye});print(rows[-1],flush=True)
out.write_text(json.dumps({'native_sha':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'frames':rows,'foot_vertices':len(foot)},indent=2))
