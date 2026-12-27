"""Reconstruct exact quad source and anatomically anchored native skinning review rig.
No dynamic motion or cloth-quality claim from static and single joint tests."""
import bpy, numpy as np, json, sys, pathlib, math, hashlib
from mathutils import Vector
role=sys.argv[sys.argv.index('--')+1]
out=pathlib.Path(__file__).resolve().parents[1]/'output'/role
g=np.load(out/'geometry.npz');rec=json.load(open(out/'native.json'))
P=g['p'];C=g['c'];F=rec['polygons']
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
coll=bpy.data.collections.new(role+' • native independent character');scene.collection.children.link(coll)
# Independently sourced joint centres, not a copy of approved hero. Human rig
# uses each role's own transformed MakeHuman landmarks; creature rig custom.
j={k.removeprefix('joint-'):np.array(v,float) for k,v in rec.get('joints',{}).items()}
armdata=bpy.data.armatures.new(role+' native anatomy');arm=bpy.data.objects.new(role+' native anatomy',armdata);coll.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT');defs=[]
def bone(n,h,t,parent=None):
 h=np.array(h,float);t=np.array(t,float)
 if np.linalg.norm(t-h)<.001:t=h+[0,0,.006]
 b=armdata.edit_bones.new(n);b.head=h;b.tail=t
 if parent:b.parent=armdata.edit_bones[parent]
 defs.append((n,h,t))
if j:
 pel=j['pelvis'];neck=j['neck'];head=np.array([0,rec['bounds'][0][1]*.10,rec['neck_plane']+.024])
 md=pel+(neck-pel)*.42;ch=pel+(neck-pel)*.75
 bone('pelvis',pel,md);bone('spine',md,ch,'pelvis');bone('chest',ch,neck,'spine');bone('neck',neck,head,'chest');bone('head',head,[0,head[1],rec['bounds'][1][2]-.010],'neck')
 for q in ['l','r']:
  sh,el,wr,pa=[j[q+'-'+s] for s in ['shoulder','elbow','hand','hand-2']]
  bone(q+'-clavicle',neck,sh,'chest');bone(q+'-upperarm',sh,el,q+'-clavicle');bone(q+'-forearm',el,wr,q+'-upperarm');bone(q+'-palm',wr,pa,q+'-forearm')
  for d in range(1,6):
   for m in range(1,4):
    n=f'{q}-finger-{d}-{m}';bone(n,j[n],j[f'{q}-finger-{d}-{m+1}'],q+'-palm' if m==1 else f'{q}-finger-{d}-{m-1}')
  hp,kn,an,ft=[j[q+'-'+s]for s in ['upper-leg','knee','ankle','foot-2']]
  bone(q+'-thigh',hp,kn,'pelvis');bone(q+'-shin',kn,an,q+'-thigh');bone(q+'-foot',an,ft,q+'-shin')
else:
 # Native sculpt coordinates in metres, independent simian anatomy.
 off=float(np.load(out.parents[1]/'work/chinni_body.npz')['p'][:,2].min())
 def pt(p):return np.array(p)-[0,0,off]
 bone('pelvis',pt([0,.026,.096]),pt([0,.014,.145]));bone('spine',pt([0,.014,.145]),pt([0,.007,.180]),'pelvis');bone('chest',pt([0,.007,.180]),pt([0,-.014,.217]),'spine');bone('neck',pt([0,-.014,.217]),pt([0,-.005,.250]),'chest');bone('head',pt([0,-.005,.250]),pt([0,-.001,.360]),'neck')
 for q,side in [('l',1),('r',-1)]:
  sh,el,wr,pa=map(pt,[[side*.055,0,.192],[side*.070,-.025,.105],[side*.097,-.067,.043],[side*.097,-.082,.034]])
  bone(q+'-clavicle',pt([0,-.014,.217]),sh,'chest');bone(q+'-upperarm',sh,el,q+'-clavicle');bone(q+'-forearm',el,wr,q+'-upperarm');bone(q+'-palm',wr,pa,q+'-forearm')
  for k in range(4):
   x=side*(.087+.008*k);a=pt([x,-.069,.038]);b=pt([x+side*.004,-.092-.005*k,.020]);mid=(a+b)*.5
   bone(f'{q}-finger-{k+2}-1',a,mid,q+'-palm');bone(f'{q}-finger-{k+2}-2',mid,b,f'{q}-finger-{k+2}-1')
  bone(q+'-finger-1-1',pt([side*.079,-.065,.048]),pt([side*.068,-.084,.035]),q+'-palm')
  hp,kn,an,ft=map(pt,[[side*.041,.028,.108],[side*.067,-.039,.062],[side*.059,-.006,.020],[side*.061,-.069,.018]])
  bone(q+'-thigh',hp,kn,'pelvis');bone(q+'-shin',kn,an,q+'-thigh');bone(q+'-foot',an,ft,q+'-shin')
 path=list(map(pt,[(0,.073,.095),(0,.111,.096),(.007,.153,.114),(.019,.184,.145),(.035,.197,.184),(.047,.181,.210),(.054,.149,.215),(.049,.125,.198),(.037,.128,.176),(.028,.148,.171)]))
 for i,(a,b) in enumerate(zip(path,path[1:])):bone(f'tail-{i}',a,b,'pelvis' if i==0 else f'tail-{i-1}')
bpy.ops.object.mode_set(mode='OBJECT');arm.show_in_front=True;arm.hide_render=True
# Conservative local joint control limits; actual hinge direction is inherited
# from the role-specific native rest skeleton and verified by small motion tests.
for pb in arm.pose.bones:
 if 'finger' in pb.name:
  con=pb.constraints.new('LIMIT_ROTATION');con.name='Candidate anatomical digit rotation bounds';con.owner_space='LOCAL';con.use_limit_x=True;con.min_x=-1.35;con.max_x=1.35;con.use_limit_y=True;con.min_y=-.36;con.max_y=.36;con.use_limit_z=True;con.min_z=-1.35;con.max_z=1.35
 elif pb.name.endswith('palm'):
  con=pb.constraints.new('LIMIT_ROTATION');con.name='Candidate wrist rotation bounds';con.owner_space='LOCAL'
  for ax,lim in [('x',.90),('y',1.0),('z',.90)]:setattr(con,'use_limit_'+ax,True);setattr(con,'min_'+ax,-lim);setattr(con,'max_'+ax,lim)
names=[i[0]for i in defs];A=np.array([i[1]for i in defs]);B=np.array([i[2]for i in defs]);D=B-A
N2=np.sum(D*D,axis=1)
def bind(o,p):
 # Head surface pieces must move as a coherent skull; clothing excludes digits.
 nn=o.name.lower();body='integrated cc0 body' in nn or 'continuous organic remeshed' in nn
 if (not body and any(k in nn for k in ['face','hair','eye','ear','muzzle','fur tuft','nose','smile','brow','kumkum'])):keep=[names.index('head')]
 elif not body and 'veil' in nn:keep=[names.index(k)for k in ['head','neck','chest','l-clavicle','r-clavicle']]
 elif not body and ('scroll case' in nn and 'strap' not in nn):keep=[names.index('pelvis')]
 elif not body and ('antidote pendant' in nn or 'tied shoulder cloth bundle' in nn):keep=[names.index('chest')]
 elif not body and ('waist' in nn or 'skirt' in nn or 'scroll case strap' in nn):keep=[names.index(k)for k in ['pelvis','spine','l-thigh','r-thigh']]
 elif not body and ('bangle' in nn or 'wrist' in nn):keep=[i for i,k in enumerate(names)if ('palm' in k or 'forearm' in k)]
 elif not body:keep=[i for i,k in enumerate(names)if not any(x in k for x in ['finger','tail','foot','head','shin'])]
 else:keep=list(range(len(names)))
 groups={};tot=np.zeros(len(p));ishead=np.zeros(len(p),bool)
 if not body and ('bangle' in nn or 'wrist' in nn):
  # Rigid bangle ring groups follow the actual side's proximal wrist/forearm;
  # no blending across palm articulation or unrelated finger joints.
  for side,sgn in [('l',1),('r',-1)]:
   ids=np.flatnonzero(sgn*p[:,0]>0);vg=o.vertex_groups.new(name=side+'-forearm');vg.add(ids.tolist(),1,'REPLACE');tot[ids]=1
  mod=o.modifiers.new('Rigid wrist accessory attachment','ARMATURE');mod.object=arm;o.parent=arm
  return {'vertex_groups':2,'min_weight_sum':float(tot.min()),'max_weight_sum':float(tot.max()),'rigid_attachment':True}
 for start in range(0,len(p),4096):
  q=p[start:start+4096];a=A[keep];d=D[keep];diff=q[:,None]-a[None];u=np.clip(np.sum(diff*d[None],axis=-1)/N2[keep],0,1);dist=np.linalg.norm(diff-u[:,:,None]*d[None],axis=-1)
  if body and j:
   # Do not let the custom head inherit distant limb/neck weights.
   headmask=q[:,2]>=rec['neck_plane']+.017;idxhead=keep.index(names.index('head'));dist[headmask,:]=1e4;dist[headmask,idxhead]=0
  k=min(3,len(keep));idx=np.argpartition(dist,k-1,axis=1)[:,:k];vd=np.take_along_axis(dist,idx,axis=1);weights=1/(vd+.0035)**5;weights/=weights.sum(1)[:,None]
  for i in range(k):
   for r in np.unique(idx[:,i]):
    ids=np.flatnonzero(idx[:,i]==r);key=names[keep[r]]
    vg=groups.get(key)
    if vg is None:vg=o.vertex_groups.new(name=key);groups[key]=vg
    for vi,val in zip(ids,weights[ids,i]):
     if val>1e-7:vg.add([int(start+vi)],float(val),'REPLACE');tot[start+vi]+=val
 mod=o.modifiers.new('Anatomically anchored review skin weights','ARMATURE');mod.object=arm;o.parent=arm
 return {'vertex_groups':len(groups),'min_weight_sum':float(tot.min()),'max_weight_sum':float(tot.max())}
report=[]
mat=bpy.data.materials.new('ARKIES • original vertex colour cel');mat.use_nodes=True
nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=nodes.get('Principled BSDF')
attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='ARKIES_sRGB';links.new(attr.outputs['Color'],bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value=.75
for name,ofs,n,*other in rec['sections']:
 fs=[tuple(int(j)-ofs for j in f) for f in F if ofs<=f[0]<ofs+n and min(f)>=ofs and max(f)<ofs+n]
 if not fs:continue
 verts=P[ofs:ofs+n]
 # Merged sections can have duplicate seam vertices; preserve exact mesh and
 # report topology rather than silently applying destructive welds.
 me=bpy.data.meshes.new(name);me.from_pydata(verts.tolist(),[],fs);me.update()
 ob=bpy.data.objects.new(name,me);coll.objects.link(ob);ob.data.materials.append(mat)
 co=me.color_attributes.new(name='ARKIES_sRGB',type='FLOAT_COLOR',domain='POINT');a=np.clip(C[ofs:ofs+n],0,1)
 a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
 rgba=np.column_stack([a,np.ones(n)]).astype(np.float32).ravel()
 co.data.foreach_set('color',rgba)
 for f in me.polygons:f.use_smooth=True
 weights=bind(ob,verts)
 report.append({'weight_check':weights,'name':ob.name,'verts':len(me.vertices),'faces':len(me.polygons),'quads':sum(len(f.vertices)==4 for f in me.polygons)})
 ob['asset_status']='STATIC CANDIDATE • not production approved'
# Retain exact original anatomical joint anchors for future weighting, hidden in viewport and render.
anchors=bpy.data.collections.new('Joint landmarks • no active rig claim');scene.collection.children.link(anchors)
for n,p in rec.get('joints',{}).items():
 o=bpy.data.objects.new(n,None);o.location=p;o.empty_display_size=.015;anchors.objects.link(o);o.hide_render=True
 anchors.hide_viewport=True;anchors.hide_render=True
# orthographic native camera set and lighting
lo=P.min(0);hi=P.max(0);center=Vector((0,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2));height=float(hi[2]-lo[2])*1.09
cam_data=bpy.data.cameras.new('Native review camera');cam=bpy.data.objects.new('Native review camera',cam_data);scene.collection.objects.link(cam);scene.camera=cam
cam_data.type='ORTHO';cam_data.ortho_scale=height if j else max(hi-lo)*1.5
world=bpy.data.worlds.new('Neutral studio');scene.world=world;world.color=(.22,.22,.22)
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.color_type='VERTEX';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.display.shading.background_type='WORLD';scene.render.resolution_x=480;scene.render.resolution_y=680;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
def point(a):
 a=math.radians(a);cam.location=center+Vector((math.sin(a),-math.cos(a),.04))*height*3
 cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
point(0)
# Evaluate actual result under native Blender bone rotations; preserve rest pose.
body=next(o for o in coll.objects if 'integrated CC0 body' in o.name or 'continuous organic remeshed' in o.name)
base=np.array([v.co for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]);rest=np.array([v.co for v in body.data.vertices]);qa={'rest_max_deviation_m':float(np.max(np.linalg.norm(base-rest,axis=1))),'bones':len(defs),'finger_bones':sum('finger' in n for n in names),'candidate_joint_limits':sum(len(pb.constraints)for pb in arm.pose.bones),'accessory_binding':'case rigid pelvis, pendant/bundle rigid chest, bangles rigid side forearm, ties remain review deform'}
for name,angle in [('r-forearm',.16),('r-finger-2-2',.28)]:
 pb=arm.pose.bones[name];pb.rotation_mode='XYZ';pb.rotation_euler.x=angle;bpy.context.view_layer.update();new=np.array([v.co for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]);mv=np.linalg.norm(new-base,axis=1);qa[name]={'angle_rad':angle,'vertices_displaced_over_0.1mm':int((mv>.0001).sum()),'max_displacement_m':float(mv.max())};pb.rotation_euler.x=0;bpy.context.view_layer.update()
arm.hide_set(True)
scene['scope']='Native rest rig with measured small-joint deformation. Dynamic motion and cloth remain unapproved.'
bpy.ops.wm.save_as_mainfile(filepath=str(out/(role+'_native.blend')),compress=True)
# render actual Blender Workbench 3/4 and front, verify by decoding outside
for a in ([0,45] if role in ['ila','tata','chinni'] else [45]):
 point(a);scene.render.filepath=str(out/('native_'+str(a)+'.png'));bpy.ops.render.render(write_still=True)
json.dump(dict(role=role,source_vertices=int(len(P)),source_faces=len(F),actual_objects=len(report),actual_vertices=sum(r['verts']for r in report),actual_faces=sum(r['faces']for r in report),actual_quads=sum(r['quads']for r in report),section_report=report,static_only=False,rigging=qa,dynamic_acceptance='RED; no complete motion or collision proof'),open(out/'native_blender_QA.json','w'),indent=2)
