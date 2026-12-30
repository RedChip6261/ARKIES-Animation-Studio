"""Native source chest emblem preservation and reference King three cloth toggles; geometry follows fitted mantle."""
import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
role,output=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(output);s=bpy.context.scene;src=pathlib.Path(bpy.data.filepath)
mantle=next(o for o in s.objects if 'native connected shoulder and long mantle' in o.name and not o.hide_render)
body=next(o for o in s.objects if 'connected cc0 body'in o.name.lower());top=next(o for o in s.objects if 'continuous fitted torso'in o.name.lower()and not o.hide_render)
N,W=140,33
def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def mat(n,h):
 c=tuple(lin(int(h[i:i+2],16)/255)for i in (0,2,4));m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.85;return m
material=mat(role+' woven shoulder fasteners','E2CFA2' if role=='king' else '55505A')
S,K=23,12
# closed smooth tube around horizontal woven toggles. Endcaps use ring fan; ends do not coincide.
F=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(S-1)for j in range(K)]
F+=[tuple(range(K-1,-1,-1)),tuple((S-1)*K+np.arange(K))]
FS=[set(a)for a in F]
originals=[o for o in s.objects if not o.hide_render and 'closed' in o.name.lower() and 'chest emblem' in o.name.lower()] if role=='kalanemi' else []
original_geoms=[];origmeshes=[]
s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for o in originals:
 m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);origmeshes.append(m)
all_toggles=[[]for _ in range(3 if role=='king' else 2)]
all_discs=[[]for _ in originals];qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,MF,ME=geom(mantle);R=V.reshape(2,N,W,3);B=[tree(v,fs)for ob in (body,top) for v,fs,e in [geom(ob)]]
 rows=[];discdata=[]
 if role=='kalanemi':
  origgeo=[geom(o)for o in originals];q=np.concatenate([a[0]for a in origgeo]);cz=(q[:,2].max()+q[:,2].min())/2;cx=(q[:,0].max()+q[:,0].min())/2
  mask=(abs(V[:,2]-cz)<.093)&(abs(V[:,0]-cx)<.07)&(V[:,1]<np.median(V[:,1]))
  yy=V[mask,1].min();dy=yy-.002-q[:,1].max()
  for i,(v,fs,e)in enumerate(origgeo):
   P=v+[0,dy,0];all_discs[i].append(P);discdata.append({'name':originals[i].name,'offset_mm':float(dy*1000),'body_contacts':len(tree(P,fs).overlap(B[0])),'shirt_contacts':len(tree(P,fs).overlap(B[1]))})
  levels=[cz-.016,cz+.016]
 else:
  # Three cream fabric bars between matching chest-level inner edges.
  ztop=geom(top)[0][:,2].max();levels=[ztop-.125,ztop-.187,ztop-.249]
 for ix,z in enumerate(levels):
  p=[]
  for sid in range(2):
   i=int(np.argmin(abs(R[sid,:60,0,2]-z)));x,y,zz=R[sid,i,0]
   # Join the true fabric edge, a short tab extends over the garment by ~8 mm.
   q=R[sid,i,2];p.append(np.array([q[0],q[1]-.0015,z]))
  left,right=p
  if role=='kalanemi':
   # Two horizontal supporting ribbons sit just beneath exact native emblem, touching coat edges.
   pass # preserve actual cloth-edge endpoints; bridge smoothly to disc at center
  out=[]
  for t in np.linspace(0,1,S):
   c=(1-t)*left+t*right; c[1]-=.006*math.sin(math.pi*t)
   if role=='kalanemi':c[1]=(1-math.sin(math.pi*t)**2)*c[1]+math.sin(math.pi*t)**2*(yy-.004)
   fac=.55+.45*math.sin(math.pi*t)**.4
   for a in np.arange(K)*2*math.pi/K:
    out.append(c+[0,.0038*fac*math.cos(a),.0065*fac*math.sin(a)])
  P=np.array(out);all_toggles[ix].append(P);tt=tree(P,F);rows.append([len(tt.overlap(t))for t in B]+[len(selfpairs(tt,FS))])
 qa.append({'frame':f,'fastener_body_top_self':rows,'disc':discdata})
for o in originals:o.hide_render=True;o.hide_viewport=True
def add_obj(name,m,poses):
 m.vertices.foreach_set('co',poses[0].astype('f').ravel());m.update();o=bpy.data.objects.new(name,m);s.collection.objects.link(o);o.matrix_world=Matrix.Identity(4);o.shape_key_add(name='Basis')
 for f,V in enumerate(poses[1:],2):
  k=o.shape_key_add(name=f'Native clasp pose {f:03}');k.data.foreach_set('co',V.astype('f').ravel())
  for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
  k.value=0
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
for i,poses in enumerate(all_toggles):
 m=bpy.data.meshes.new(role+f' woven toggle {i}');m.from_pydata(poses[0].tolist(),[],F);m.update();m.materials.append(material)
 for p in m.polygons:p.use_smooth=True
 add_obj(role+f' • connected cloak woven toggle {i}',m,poses)
for i,poses in enumerate(all_discs):add_obj(role+' • preserved outer '+originals[i].name,origmeshes[i],poses)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'candidate_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':qa},indent=2))
print('max fastener hits',max(sum(sum(x)for x in r['fastener_body_top_self'])for r in qa),flush=True)
