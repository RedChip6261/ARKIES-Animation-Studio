"""Native coordinated facial expression studies using shared smoothly weighted
deformation of integrated skin + original geometry facial components. Neutral
identity and all bones preserved. These are subtle closed-mouth acting keys,
NOT phoneme/lip-sync or complete facial animation."""
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];o=Path(__file__).resolve().parents[1]/'output'/role
R=json.load(open(o/'native.json'));d=R['design'];src=np.load(o/'native_eval.npz')
z0=R['neck_plane'];h=d['height']-z0;w=d['face']['width']/2*(d['height']/1.70)**.18
cy=R['joints']['joint-neck'][1]-.010
def ga(x,a,b):return np.exp(-((x-a)/b)**2)
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def expr(q,kind):
 x=q[:,0];y=q[:,1];z=q[:,2];u=x/w;v=(z-z0)/h
 front=smooth(cy+.006,cy-.035,y)
 k=.043 if d['costume']=='royal' else {'child':.044,'teen':.037,'young':.033,'adult':.028,'mature':.023}[d['stage']]
 vc=v+k*ga(v,.51,.26)
 active=smooth(0,.09,v)*smooth(.94,.85,v)*front
 dx=np.zeros_like(x);dy=dx.copy();dz=dx.copy()
 corners=ga(abs(u),.32,.17)*ga(vc,.22,.063)
 cheeks=ga(abs(u),.55,.25)*ga(vc,.385,.125)
 orbital=ga(abs(u),.48,.30)*ga(vc,.532,.065)
 inner_brow=ga(abs(u),.24,.19)*ga(vc,.63,.064)
 outer_brow=ga(abs(u),.70,.20)*ga(vc,.63,.064)
 if kind=='Warm smile':
  dz=.0060*corners+.0029*cheeks-(vc-.532)*h*.20*orbital
  dx=np.sign(x)*.0017*corners;dy=-.0018*cheeks
 elif kind=='Concern':
  dz=.0038*inner_brow-.0017*outer_brow-.0036*corners
  dx=-np.sign(x)*.0010*inner_brow;dy=-.0008*inner_brow
 elif kind=='Focus':
  dz=-.0031*inner_brow+.0010*outer_brow-(vc-.536)*h*.26*orbital
  dx=-np.sign(x)*.0012*inner_brow
 scale=h/.23;return q+np.column_stack([dx,dy,dz])*active[:,None]*scale
body=next(ob for ob in bpy.data.objects if ob.type=='MESH' and ob.name.startswith('Anatomy'))
B=[tuple(f.vertices)for f in body.data.polygons];sets=[set(f) for f in B]
affected=[]
for n,a,count,*_ in R['sections']:
 if not n.startswith(('Anatomy','Face')) or 'ear ' in n:continue
 ob=bpy.data.objects[n]
 q=np.array([tuple(v.co)for v in ob.data.vertices],np.float32)
 if ob.data.shape_keys is None:ob.shape_key_add(name='Basis',from_mix=False)
 if n.startswith('Face • eye'):
  key=ob.data.shape_keys.key_blocks.get('Blink study') or ob.shape_key_add(name='Blink study',from_mix=False)
  p=q.copy()
  # The authored eye section has known native mesh ranges: iris/sclera patch
  # 31*84, lid hood 7*84, lash 6*84, two rails 8*84 each, brows 9*84.
  # This closes the actual sclera behind the skin and moves only eye/lid
  # geometry, not the independent eyebrow. A narrow curved lid crease remains.
  if len(q)==5796:
   tt=np.clip((np.abs(q[:,0])-.015*(w/.082))/(.041*(w/.082)*d['face']['eye']),0,1)
   yy=.532+(.045 if d['costume']=='royal' else .040 if d['costume']=='athlete' else .024)*(tt-.5)+d['face']['eyeslope']*.12*(tt-.5)
   yy-=.006*np.sin(np.pi*tt)
   k=.043 if d['costume']=='royal' else {'child':.044,'teen':.037,'young':.033,'adult':.028,'mature':.023}[d['stage']]
   yy-=k*ga(yy,.51,.26)*smooth(0,.055,yy)*smooth(1,.94,yy)
   center=z0+h*yy
   p[:2604,2]=center[:2604];p[:2604,1]+=.0035
   p[2604:5040,2]=center[2604:5040]+.065*(q[2604:5040,2]-center[2604:5040])
  else:
   center=z0+(.489 if d['costume']=='royal' else .532)*h
   strength=smooth(.088*h,.050*h,np.abs(q[:,2]-center));p[:,2]=q[:,2]+strength*(center+.04*(q[:,2]-center)-q[:,2])
  key.data.foreach_set('co',p.astype(np.float32).ravel());key.value=0

 for kind in ['Warm smile','Concern','Focus']:
  key=ob.shape_key_add(name=kind,from_mix=False)
  p=expr(q,kind)
  key.data.foreach_set('co',p.astype(np.float32).ravel());key.value=0;key.slider_min=0;key.slider_max=1
 affected.append(n)
def pts(ob):
 m=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);return p.reshape(-1,3)
def eval_state(kind):
 for ob in bpy.data.objects:
  if ob.type!='MESH' or not ob.data.shape_keys:continue
  for key in ob.data.shape_keys.key_blocks:
   if key.name!='Basis':key.value=1 if key.name==kind else 0
 bpy.context.view_layer.update()
 P=src['p'].copy()
 for n,a,count,*_ in R['sections']:P[a:a+count]=pts(bpy.data.objects[n])
 bodyp=pts(body);tree=BVHTree.FromPolygons([Vector(v)for v in bodyp],B,all_triangles=False,epsilon=0)
 selfpairs=sum(i<j and not sets[i].intersection(sets[j])for i,j in tree.overlap(tree))
 return P,int(selfpairs)
report=[]
for kind in ['Warm smile','Concern','Focus','Blink study']:
 P,selfpairs=eval_state(kind);delta=np.linalg.norm(P-src['p'],axis=1)
 key=kind.lower().replace(' ','_')
 np.savez_compressed(o/f'expression_{key}.npz',p=P,tri=src['tri'],c=src['c'])
 report.append({'expression':kind,'moved_vertices':int((delta>.00005).sum()),'max_mm':float(delta.max()*1000),'body_self_pairs':selfpairs,'packet':f'expression_{key}.npz','pass':not selfpairs})
P,selfpairs=eval_state('')
err=float(np.abs(P-src['p']).max())
(o/'expression_qa.json').write_text(json.dumps({'role':role,'affected_components':affected,'neutral_restore_error_m':err,'body_self_pairs_neutral':selfpairs,'tests':report,'scope':'Closed-mouth expression key studies only; no phoneme/viseme, tear dynamics or full facial muscle deformation validated'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_expression_study.blend')),compress=True)
print(role,[(x['expression'],x['moved_vertices'],x['body_self_pairs'])for x in report],err,flush=True)
