"""Exact source portrait eye(u)/surface/paint technique, fitted onto independent adult ocular anatomy.
Experimental review candidate: actual role mesh, no Krishna face/eye mesh copied. Old eye objects retained hidden.
"""
import os
import bpy,numpy as np,math,pathlib,sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(os.environ.get('ARKIES_FORMULA_WORKDIR',str(pathlib.Path.cwd())));O=D/'eye_formula_trials';O.mkdir(exist_ok=True)
def sm(a,b,x):u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def ga(x,c,w):return math.exp(-((x-c)/w)**2)
def rgb(c):return np.array([(c>>16&255)/255,(c>>8&255)/255,(c&255)/255])
def mix(a,b,t):return a*(1-t)+b*t
def resolve_head_bone(arm):
 # Vertex-group order is not anatomy: some source rigs list Pelvis first even
 # though the actual source eyes have Head weights. Never fall back to group 0.
 if arm is None: raise RuntimeError("Native armature missing for facial attachment")
 matches=[b.name for b in arm.data.bones if b.name.casefold()=="head"]
 if len(matches)!=1: raise RuntimeError(f"Expected exactly one native Head bone, got {matches}")
 return matches[0]
def tree(o):return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons],all_triangles=False,epsilon=0)
def main(role):
 p=D/'refined'/(role+'_formula_refined.blend');youth=False
 if not p.exists():raise FileNotFoundError(p)
 if role.startswith('family_') or role in ('karthik','karthik_follower','student','competitor','boy','child','traveller','villager','attendant','messenger','healer','mother','sister','tata','ila','vishakha','elder'):
  p=D/'formula_final'/(role+'_formula_final.blend');youth=True
 bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene;objs=[o for o in s.objects if o.type=='MESH'];skin=next(o for o in objs if 'connected cc0 body' in o.name.lower() or ('integrated' in o.name.lower() and 'body' in o.name.lower()));eyes=[o for o in objs if 'actual convex ocular globe' in o.name.lower() or youth and 'eye, lids' in o.name.lower()];assert len(eyes)==2
 arm=next((x for x in s.objects if x.type=='ARMATURE'),None);mat=skin.data.materials[0];sk=tree(skin);profile=next(x for x in json.load(open(D/'independent_profiles.json')) if x['id']==role);an,des=profile['anatomy'],profile['design'];age=an['ageMarks'].get('skinSag',0);eye_factor=des.get('eye',1);opacity=[];checks=[]
 for eye_obj in eyes:
  Q=np.array([v.co[:] for v in eye_obj.data.vertices]);
  if youth:
   adj=[[]for _ in Q]
   for edge in eye_obj.data.edges:
    a,b=edge.vertices;adj[a].append(b);adj[b].append(a)
   seen=set();cc=[]
   for i in range(len(adj)):
    if i in seen:continue
    stack=[i];seen.add(i);comp=[]
    while stack:
     z=stack.pop();comp.append(z)
     for j in adj[z]:
      if j not in seen:seen.add(j);stack.append(j)
    cc.append(comp)
   Q=Q[max(cc,key=len)]
  c=(Q.max(0)+Q.min(0))*.5;side=1 if c[0]>0 else -1;et=tree(eye_obj);width=float(Q[:,0].max()-Q[:,0].min())*(.98-.07*age if youth else .95-.07*age);zs=width/18.1;xs=width/18.1;opening=max(.87,min(1.13,1+.24*(eye_factor-.90)-.19*age));tilt=.30 if des.get('face') in ('stern','strict','cold') else .03;bone=resolve_head_bone(arm)
  def eye(u,shut=0):
   w=max(.00012,math.sin(math.pi*u))**.76;center=21.25+1.55*u+tilt*(u-.44);a=3.65*w*(1.12-.22*u);b=2.57*w;bottom=center-b+.65*shut*w;upper=bottom+(a+b)*(1-.989*shut)*opening;return 5.65+18.1*u,bottom,upper
  def point(x,y,depth):
   xx=float(c[0]+side*(x-14.7)*xs);zz=float(c[2]+(y-22.31)*zs);origin=Vector((xx,-1,zz));direction=Vector((0,1,0));hits=[]
   for t in (sk,et):
    loc,n,i,d=t.ray_cast(origin,direction,2.)
    if loc is not None:hits.append((loc,n))
   if not hits:raise RuntimeError('eye surface ray missed')
   loc,n=min(hits,key=lambda h:h[0].y);return tuple((loc+Vector((0,-depth*zs,0))))
  def surface(shut=0):
   P=[];C=[];F=[];nu=40;nv=14
   for i in range(nu+1):
    u=i/nu;x,bot,top=eye(u,shut)
    for j in range(nv+1):
     v=j/nv;y=mix(bot,top,v);P.append(point(x,y,.30+.55*math.sin(math.pi*v)*math.sin(math.pi*u)));dx=x-13.35;dy=y-22.31;rad=math.sqrt(dx*dx/1.02+dy*dy*.855);rim=mix(rgb(0xffedde),rgb(0xc59e93),sm(.5,1,v)*.82);iris=mix(rgb(0x92592c),rgb(0x381b24),sm(-2,.8,dy));col=mix(mix(rgb(0x160e1b),iris,sm(1.64,2.05,rad)),rgb(0x190f1b),sm(3.33,3.95,rad));col=mix(col,rim,sm(4,4.38,rad));spec=ga(dx,-1.56,.63)*ga(dy,1.03,.66)+ga(dx,1.9,.35)*ga(dy,-1.9,.35);col=mix(col,rgb(0xfffdf7),min(1,spec*3));C.append([*col,1])
   for i in range(nu):
    for j in range(nv):
     a=i*(nv+1)+j;b=a+nv+1;F.append((a,b,b+1,a+1) if side>0 else (a,a+1,b+1,b))
   return P,C,F
  def make(name,P,C,F):
   m=bpy.data.meshes.new(name);m.from_pydata(P,[],F);m.update();o=bpy.data.objects.new(name,m);s.collection.objects.link(o);m.materials.append(mat);a=m.color_attributes.new(name='ARKIESTint',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color_srgb',np.asarray(C,dtype='f').ravel());a=m.color_attributes.new(name='ARKIES_sRGB',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color_srgb',np.asarray(C,dtype='f').ravel());
   for f in m.polygons:f.use_smooth=True
   if arm and bone:
    g=o.vertex_groups.new(name=bone);g.add(list(range(len(P))),1.,'REPLACE');o.parent=arm;mod=o.modifiers.new('Role own native head attachment','ARMATURE');mod.object=arm
   return o
  P,C,F=surface();o=make(f'Sunforge • source fitted eye paint {side:+}',P,C,F);o.shape_key_add(name='Basis');blink=o.shape_key_add(name='blink');blinkP,_,_=surface(1.);blink.data.foreach_set('co',np.asarray(blinkP,dtype='f').ravel())
  if arm:
   if 'facial_blink' not in arm:arm['facial_blink']=0.
   dr=blink.driver_add('value').driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='blink';v.type='SINGLE_PROP';v.targets[0].id=arm;v.targets[0].data_path='["facial_blink"]';dr.expression='blink'
  # Upper/lower source paint ribbons share the exact blink motion rather than freezing on closed eyes.
  def bind_blink(o,P):
   if o.data.shape_keys is None:o.shape_key_add(name='Basis')
   k=o.shape_key_add(name='blink');k.data.foreach_set('co',np.asarray(P,dtype='f').ravel())
   if arm:
    if 'facial_blink' not in arm:arm['facial_blink']=0.
    dr=k.driver_add('value').driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='blink';v.type='SINGLE_PROP';v.targets[0].id=arm;v.targets[0].data_path='["facial_blink"]';dr.expression='blink'
  for upper in [True,False]:
   def ribbon(shut):
    P=[];C=[];F=[];N=40;W=5
    for i in range(N+1):
     u=i/N;x,bot,top=eye(u,shut);y=(top+.09) if upper else bot;h=(.13+.57*math.sin(math.pi*u*.85)+u*.44) if upper else (.11+.23*u+.21*sm(.7,.98,u));
     for j in range(W):
      v=j/(W-1)*2-1;P.append(point(x,y+v*h,.82 if upper else .50));C.append([*rgb(0x241526 if upper else 0x582b28),1])
    for i in range(N):
     for j in range(W-1):
      a=i*W+j;b=a+W;F.append((a,b,b+1,a+1)if side>0 else(a,a+1,b+1,b))
    return P,C,F
   P,C,F=ribbon(0);r=make(f'Sunforge • source fitted {"upper lash" if upper else "lower lid"} paint {side:+}',P,C,F);bind_blink(r,ribbon(1)[0])
  if not youth:
   # Original source eyebrow six station paint path. Actual native profile controls width/age/intent.
   B=np.array([[4.3,27.4,.17],[6.2,28.18,1.2],[12.3,30.05,1.73],[18.3,31.42,1.31],[21.3,31.05,.9],[25.5,28.94,.04]])
   def curve(t):
    i=min(len(B)-2,int(t));f=t-i;a,b,c2,d=B[max(0,i-1)],B[i],B[i+1],B[min(len(B)-1,i+2)];return .5*((2*b)+(-a+c2)*f+(2*a-5*b+4*c2-d)*f*f+(-a+3*b-3*c2+d)*f*f*f)
   P=[];C=[];F=[];N=42;W=7;
   for i in range(N):
    t=i/(N-1)*(len(B)-1);x,y,w=curve(t);width_b=max(.68,min(1.10,.85+.20*(des.get('width',1)-.8)));y=22.31+(y-22.31)*(.82-.16*age);w=max(.045,w*width_b)
    for j in range(W):
     u=j/(W-1)*2-1;P.append(point(x,y+u*w,.42+.10*(1-u*u)));C.append([*rgb(0x817576 if age>.5 else 0x291a25),1])
   for i in range(N-1):
    for j in range(W-1):
     a=i*W+j;b=a+W;F.append((a,b,b+1,a+1) if side>0 else(a,a+1,b+1,b))
   make(f'Sunforge • source fitted brow paint {side:+}',P,C,F)
   for q in objs:
    if 'brow' in q.name.lower() and (' -1' in q.name if side<0 else ' 1' in q.name):q.hide_render=True
  eye_obj.hide_render=True
  for q in objs:
   if 'visibility-derived' in q.name.lower() and q.name.endswith(' l' if side<0 else ' r'):q.hide_render=True
  checks.append({'side':side,'eye_width_mm':width*1000,'patch_vertices':len(surface()[0]),'native_Blink_shape':True,'fitted_source_geometry':'40x14 original surface, 40x5 upper/lower ribbons, existing own skin/ocular raycast'})
 output=O/(role+'_formula_final.blend');bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True);json.dump({'role':role,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'eyes':checks,'scope':'Original mathematical surface fitted to independent native actor; neutral review only, lid motion not approved.'},open(O/(role+'_eye_QA.json'),'w'),indent=2);print(role,checks,flush=True)
for role in sys.argv[sys.argv.index('--')+1:]:
 try:main(role)
 except Exception as e:print(role,'ERROR',repr(e),flush=True);import traceback;traceback.print_exc()
