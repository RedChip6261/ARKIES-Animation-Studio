"""Use exact Sunforge portrait brow stations & swept groom construction as native surface-fitted adornment, not a recolor.
The original approved Krishna source is never edited. The target head is an independent actual native mesh.
"""
import os
import bpy,numpy as np,sys,math,json,pathlib,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(os.environ.get('ARKIES_FORMULA_WORKDIR',str(pathlib.Path.cwd())));O=D/'refined';out=D/'formula_final';out.mkdir(exist_ok=True)
# Original src/portrait.js exact eyebrow path with per-role width/tilt adaptation kept explicit.
BROW=np.array([[4.3,27.4,.17],[6.2,28.18,1.2],[12.3,30.05,1.73],[18.3,31.42,1.31],[21.3,31.05,.9],[25.5,28.94,.04]])
# Family-specific artist settings from their independent authored design profiles.
STYLE={'family_a':(.78,.92,0.0,12,1.55,.00135),'family_b':(1.03,.86,-.9,13,1.58,.0018),'family_c':(.76,.72,-.5,12,1.57,.00115),'family_d':(.74,.78,.4,11,1.32,.0019),
 'ila':(.86,.94,.2,14,1.5,.0016),'mother':(.82,.9,0.,12,1.56,.00135),'sister':(.76,.91,.2,13,1.5,.00145),'healer':(.83,.84,-.15,12,1.5,.00135),'elder':(.83,.65,-.65,11,1.6,.0010),'tata':(.92,.66,-.6,11,1.6,.00105),'vishakha':(.93,.9,-.2,13,1.5,.0015)}
def resolve_head_bone(arm):
 # Vertex-group order is not anatomy: some source rigs list Pelvis first even
 # though the actual source eyes have Head weights. Never fall back to group 0.
 if arm is None: raise RuntimeError("Native armature missing for facial attachment")
 matches=[b.name for b in arm.data.bones if b.name.casefold()=="head"]
 if len(matches)!=1: raise RuntimeError(f"Expected exactly one native Head bone, got {matches}")
 return matches[0]
def tree(o):return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons],all_triangles=False,epsilon=0)
def arr(o):return np.array([v.co[:] for v in o.data.vertices],dtype='f')
def interp(t,points):
 i=max(0,min(len(points)-2,int(t)));f=t-i;p0=points[max(0,i-1)];p1=points[i];p2=points[i+1];p3=points[min(len(points)-1,i+2)];return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f*f*f)
def make(name,verts,faces,colors,arm,bone,mat):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);m.materials.append(mat);a=m.color_attributes.new(name='ARKIES_sRGB',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color_srgb',np.asarray(colors,dtype='f').ravel());
 for nm in ('ARKIES_tint','ARKIESTint'):
  a2=m.color_attributes.new(name=nm,type='FLOAT_COLOR',domain='POINT');a2.data.foreach_set('color_srgb',np.asarray(colors,dtype='f').ravel())
 for p in m.polygons:p.use_smooth=True
 if arm and bone:
  g=o.vertex_groups.new(name=bone);g.add(list(range(len(verts))),1.,'REPLACE');o.parent=arm;mod=o.modifiers.new('Exact native head rig attachment','ARMATURE');mod.object=arm
 return o

def process(role):
 p=O/(role+'_formula_refined.blend');bpy.ops.wm.open_mainfile(filepath=str(p));scene=bpy.context.scene;objs=[o for o in scene.objects if o.type=='MESH'];skin=next(o for o in objs if 'integrated' in o.name.lower() and 'body' in o.name.lower());eyes=[o for o in objs if 'eye, lids' in o.name.lower()];cap=next((o for o in objs if 'hair' in o.name.lower() and ('scalp' in o.name.lower() or 'cap' in o.name.lower())),None);arm=next((o for o in scene.objects if o.type=='ARMATURE'),None);bone=resolve_head_bone(arm);mat=skin.data.materials[0];
 e=[arr(o) for o in eyes];ec=np.array([(q.min(0)+q.max(0))/2 for q in e]);ea=float(np.mean(abs(ec[:,0])));ey=float(np.mean(ec[:,1]));ez=float(np.mean(ec[:,2]));body=arr(skin);top=float(body[:,2].max());zs=max(.002,min(.0035,(top-ez)/(62-22.3)));xs=ea/13.35
 profile=next((z for z in json.load(open(D/'independent_profiles.json')) if z['id']==role),None);des=profile['design'] if profile else {};an=profile['anatomy'] if profile else {};age=an.get('ageMarks',{}).get('skinSag',0);default=(float(np.clip(.78+.25*(des.get('width',1)-.75),.72,1.12)),.84-.12*age,(-.6 if des.get('face') in ('stern','strict','cold') else .2 if des.get('child') else 0),int(10+3*des.get('width',1)),1.47-.10*int(des.get('child',False)),.0012+.0004*int(des.get('child',False)));width,lift,bias,count,end,relief=STYLE.get(role,default);isold=role in ('family_c','elder','tata') or age>.5;bcol=np.array([.46,.43,.42] if isold else [.16,.102,.145]);sk=tree(skin);brows=[];original_brow_suppression=0
 def hit(x,z):
  a=sk.ray_cast(Vector((x,-1.,z)),Vector((0,1,0)),2.0);return a
 # Exact connected component identification from native eye geometry: the brow is
 # the isolated highest component (756 vertices in the source family meshes).
 # Hide only its polygons, retain its rig/shape-key topology unchanged.
 for o in eyes:
  q=arr(o);adj=[[] for _ in q]
  for ed in o.data.edges:
   a,b=ed.vertices;adj[a].append(b);adj[b].append(a)
  seen=set();components=[]
  for ii in range(len(q)):
   if ii in seen:continue
   todo=[ii];seen.add(ii);comp=[]
   while todo:
    v=todo.pop();comp.append(v)
    for j in adj[v]:
     if j not in seen:seen.add(j);todo.append(j)
   components.append(comp)
  candidates=[c for c in components if len(c)>20 and np.max(q[c,2])>ez+.01]
  if not candidates:raise RuntimeError('No isolated native brow component')
  comp=max(candidates,key=lambda c:float(np.mean(q[c,2])));hide=set(comp);original_brow_suppression+=len(comp)
  marker=o.data.attributes.get('CZ_hidden_old_brow') or o.data.attributes.new('CZ_hidden_old_brow','BOOLEAN','FACE')
  invisible=bpy.data.materials.get('Superseded original brow component • hidden')
  if invisible is None:
   invisible=bpy.data.materials.new('Superseded original brow component • hidden');invisible.use_nodes=True;no=invisible.node_tree.nodes;no.clear();a=no.new('ShaderNodeBsdfTransparent');b=no.new('ShaderNodeOutputMaterial');invisible.node_tree.links.new(a.outputs[0],b.inputs[0]);
  o.data.materials.append(invisible);slot=len(o.data.materials)-1
  hidden_ids=[f.index for f in o.data.polygons if all(v in hide for v in f.vertices)];o['CZ_hidden_brow_polygon_indices']=hidden_ids
  for idx in hidden_ids:o.data.polygons[idx].material_index=slot
  flags=np.zeros(len(o.data.polygons),dtype=bool);flags[hidden_ids]=True;o.data.attributes.get('CZ_hidden_old_brow').data.foreach_set('value',flags)
 for s in (-1,1):
  verts=[];cols=[];faces=[];missing=0;clear=[];nx=42;ny=7
  for i in range(nx):
   t=i/(nx-1)*(len(BROW)-1);u,v,w=interp(t,BROW);x=s*u*xs;z=ez+(v-22.31)*zs*lift+zs*bias*(.15+.85*math.sin(i/(nx-1)*math.pi));half=max(.00012,w*zs*width)
   for j in range(ny):
    a=j/(ny-1)*2-1;zz=z+a*half;loc,n,idx,dist=hit(float(x),float(zz));
    if loc is None:missing+=1;loc=Vector((x,ey,zz));n=Vector((0,-1,0))
    # Exactly source paint() surface-fit concept and station profile, real depth on an independent skull.
    depth=.00058+.00035*(1-a*a);vtx=loc+n*depth;verts.append(tuple(vtx));clear.append(float((vtx-loc).length));c=bcol*(.91+.13*(1-a*a)+.07*math.sin(i*.55));cols.append([*np.clip(c,0,1),1])
  for i in range(nx-1):
   for j in range(ny-1):
    a=i*ny+j;b=a+ny;faces.append((a,a+1,b+1,b) if s>0 else (a,b,b+1,a+1))
  if missing:raise RuntimeError(f'{role} brow {s} ray fit missed {missing}')
  o=make(f'Sunforge • surface fitted brow {s:+}',verts,faces,cols,arm,bone,mat);brows.append({'side':s,'verts':len(verts),'quads':len(faces),'rays_missing':missing,'surface_distance_mm':[1000*min(clear),1000*max(clear)]})
 # The original groom uses swept curved directional locks with taper, radial contour
 # and source vertex tint (gaussian along the lock). Fit independent locks on actual scalp.
 locks=[]
 if cap:
  ct=tree(cap);cp=arr(cap);center=Vector(((cp[:,0].min()+cp[:,0].max())/2,(cp[:,1].min()+cp[:,1].max())/2,ez+zs*6));ac=cap.data.color_attributes.get('ARKIES_sRGB') or cap.data.color_attributes.get('ARKIES_tint') or cap.data.color_attributes.get('ARKIESTint');cc=np.empty(len(cp)*4,'f');ac.data.foreach_get('color_srgb',cc);base=np.median(cc.reshape(-1,4)[:,:3],axis=0);verts=[];faces=[];colors=[];raymiss=0;fitdist=[];nrows=25;ncols=9
  for j in range(count):
   start=(j+.31)*math.tau/count;stop=end+(0.32 if math.cos(start)<-.25 else -0.24 if math.cos(start)>.55 else 0)
   locs=[];cs=[];failed=False
   for i in range(nrows):
    t=i/(nrows-1);phi=.17+(stop-.17)*t;theta=start+(.30 if role not in ('family_b','family_d') else .48)*math.sin(math.pi*t*.85);half=.11*(math.sin(math.pi*t)**.63)+.015
    for k in range(ncols):
     u=2*k/(ncols-1)-1;a=theta+u*half;direction=Vector((math.sin(a)*math.sin(phi),-math.cos(a)*math.sin(phi),math.cos(phi)));ray=ct.ray_cast(center+direction*.7,-direction,1.4);loc,n,idx,d=ray
     if loc is None:failed=True;raymiss+=1;break
     dep=.00020+relief*(math.sin(math.pi*t)**.70)*max(0,1-u*u)**1.5
     # Original lock() tint: .83+.19*cos(a) + .09*ga(f,.42,.19) + .05*cos(4a+2f), adapted to role palette.
     tone=.89+.14*math.cos(u*math.pi/2)+.07*math.exp(-((t-.42)/.19)**2)+.026*math.cos(u*math.pi*2+t*2+j)
     vtx=loc+n*dep;locs.append(tuple(vtx));cs.append([*np.clip(base*tone*(.97+.07*math.cos(j*3)),0,1),1]);fitdist.append(float(dep))
    if failed:break
   if failed:continue
   off=len(verts);verts.extend(locs);colors.extend(cs)
   for i in range(nrows-1):
    for k in range(ncols-1):
     a=off+i*ncols+k;b=a+ncols;faces.append((a,b,b+1,a+1))
   locks.append(j)
  if verts:make('Sunforge • independently swept fitted scalp locks',verts,faces,colors,arm,bone,mat)
  lockinfo={'accepted_locks':len(locks),'planned_locks':count,'rays_missing':raymiss,'vertices':len(verts),'quads':len(faces),'surface_relief_mm':[1000*min(fitdist),1000*max(fitdist)] if fitdist else []}
 else:lockinfo={'status':'no compatible scalp section; retained current hair'}
 scene['CodeZero_surface_fit']='Sunforge original surface-fitted brow stations; separately fitted actual native skull, independent sculpted hair lock sweep. Review only.';filepath=out/(role+'_formula_final.blend');bpy.ops.wm.save_as_mainfile(filepath=str(filepath),compress=True);report={'role':role,'parent_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(filepath.read_bytes()).hexdigest(),'brows':brows,'buried_native_brow_vertices_adjusted':original_brow_suppression,'scalp':lockinfo,'attachment_native_bone':bone,'scope':'Real native surface-fitted geometry, two brow meshes, separately authored scalp locks; exact source station method not Krishna face. Brow static fit measured; full expression/motion validation still pending.'};json.dump(report,open(out/(role+'_surface_fit_QA.json'),'w'),indent=2);print(role,report['brows'],lockinfo,flush=True)
for r in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['family_a','family_b','family_c','family_d']:
 try:process(r)
 except Exception as e:print(r,'ERROR',repr(e),flush=True);import traceback;traceback.print_exc()
