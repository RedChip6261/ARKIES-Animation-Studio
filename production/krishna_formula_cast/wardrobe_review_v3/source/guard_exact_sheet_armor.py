"""Guard's exact original role sheet has dark torso cloth and three curved gold quilted chest bands + two shoulder pieces.
Remove the wrong dark rectangular placket only in a reversible native candidate, fit actual sewn cloth bands against its own real torso.
Use Sunforge source curved vest/sash band and surface-fit pattern method; keep own independent body and native rig.
"""
import bpy,numpy as np,math,pathlib,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path('/tmp/cast_quality/fast');SOURCE=D/'wardrobe_v3/guard_formula_final.blend';OUT=D/'reference_wardrobe';OUT.mkdir(exist_ok=True);bpy.ops.wm.open_mainfile(filepath=str(SOURCE));s=bpy.context.scene;objs=[o for o in s.objects if o.type=='MESH' and not o.hide_render];torso=next(o for o in objs if 'continuous fitted torso' in o.name.lower());body=next(o for o in objs if 'connected cc0 body' in o.name.lower());arm=next(o for o in s.objects if o.type=='ARMATURE');old=[o for o in objs if any(k in o.name.lower()for k in ['guard woven protective placket','guard quilted chevron stitch'])];q=np.array([v.co[:]for v in torso.data.vertices],dtype='f');faces=[tuple(f.vertices)for f in torso.data.polygons];tree=BVHTree.FromPolygons(q.tolist(),faces,all_triangles=False,epsilon=0);B=BVHTree.FromPolygons([v.co[:]for v in body.data.vertices],[tuple(f.vertices)for f in body.data.polygons],all_triangles=False,epsilon=0);zl,zh=float(q[:,2].min()),float(q[:,2].max());H=zh-zl

def rgb(s):s=s.lstrip('#');return np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])
profile=next(x['design']for x in json.load(open(D/'independent_profiles.json'))if x['id']=='guard');pal=profile['colors'];gold=rgb(pal[2]);base=rgb(pal[1]);pant=rgb(pal[0]);hair=rgb(profile['hairc']);
# Retain actual authored crease shade variation and explicitly align original sheet palette.
for o in objs:
 n=o.name.lower();target=None
 if o==torso:target=base
 elif 'bifurcating tailored dhoti' in n:target=pant
 elif 'wrapped head cloth' in n:target=hair
 if target is None:continue
 a=o.data.color_attributes.get('ARKIESTint');v=np.empty(len(o.data.vertices)*4,'f');a.data.foreach_get('color_srgb',v);v=v.reshape(-1,4);lum=np.mean(v[:,:3],axis=1);gain=np.clip(lum/max(.01,np.median(lum)),.72,1.20);v[:,:3]=np.clip(target*gain[:,None],0,1);a.data.foreach_set('color_srgb',v.ravel())
mat=torso.data.materials[0];groupnames={g.index:g.name for g in torso.vertex_groups};new=[];report=[]
# actual torso hit at x/z, not an invented planar patch

def make(label,grid):
 V=[];C=[];support=[];F=[];U=37;W=9
 for i in range(U):
  u=2*i/(U-1)-1
  for j in range(W):
   v=2*j/(W-1)-1;x,z=grid(u,v);loc,n,idx,d=tree.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)
   if loc is None:raise RuntimeError(f'{label} garment surface miss')
   if n.y>0:n=-n
   dep=.00075+.00065*(1-v*v)*(.85+.15*math.cos(u*3));p=loc+n*dep;V.append(tuple(p));support.append((idx,loc,float(dep)));col=gold*(.90+.12*(1-v*v)+.06*math.sin(u*5));C.append([*np.clip(col,0,1),1])
 for i in range(U-1):
  for j in range(W-1):a=i*W+j;b=a+W;F.append((a,b,b+1,a+1))
 tr=BVHTree.FromPolygons(V,F,all_triangles=False,epsilon=0);fset=[set(f)for f in F];cross=len(tr.overlap(B));selfc=sum(a<b and not fset[a]&fset[b]for a,b in tr.overlap(tr));assert cross==0 and selfc==0,(label,cross,selfc)
 m=bpy.data.meshes.new(label);m.from_pydata(V,[],F);m.update();o=bpy.data.objects.new(label,m);s.collection.objects.link(o);m.materials.append(mat);col=m.color_attributes.new(name='ARKIESTint',type='FLOAT_COLOR',domain='POINT');col.data.foreach_set('color_srgb',np.asarray(C,'f').ravel());col=m.color_attributes.new(name='ARKIES_sRGB',type='FLOAT_COLOR',domain='POINT');col.data.foreach_set('color_srgb',np.asarray(C,'f').ravel());
 for face in m.polygons:face.use_smooth=True
 groups={b.name:o.vertex_groups.new(name=b.name)for b in arm.data.bones};
 for j,(idx,loc,dep)in enumerate(support):
  inds=np.array(torso.data.polygons[idx].vertices);v=q[inds];weights=1/(np.linalg.norm(v-np.array(loc),axis=1)+.00015);weights/=weights.sum();ww={}
  for ix,a in zip(inds,weights):
   for g in torso.data.vertices[int(ix)].groups:
    nm=groupnames[g.group];ww[nm]=ww.get(nm,0)+float(a)*g.weight
  top=sorted(ww.items(),key=lambda x:x[1],reverse=True)[:4];tot=sum(x[1]for x in top)
  for nm,w in top:
   if nm in groups and tot>0:groups[nm].add([j],w/tot,'REPLACE')
 o.parent=arm;md=o.modifiers.new('Actual native torso weight transfer','ARMATURE');md.object=arm;new.append(o);report.append({'mesh':label,'vertices':len(V),'actual_body_cross':cross,'self':selfc,'support_mm':[min(x[2]for x in support)*1000,max(x[2]for x in support)*1000]})
# Original vector reference's three broad curved golden bands across the chest, actual torso surface.
for j,level in enumerate([.29,.44,.58]):
 def f(u,v,level=level):
  return .137*u, zl+H*level+.016*(u*u)+v*.012*(.93+.07*(1-u*u))
 make(f'Wardrobe • exact-sheet curved quilted gold chest band {j+1}',f)
# Original shoulder panels follow natural chest/shoulder curve, not flat rectangles.
for side in (-1,1):
 def f(u,v,side=side):
  z=zl+H*(.70+.21*(u+1)/2);x=side*(.095+.030*(u+1)/2+v*.026*(.8+.2*(u+1)/2));return x,z
 make(f'Wardrobe • exact-sheet fitted gold shoulder piece {side:+}',f)
for o in old:o.hide_render=True;o.hide_viewport=True
path=OUT/'guard_formula_final.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True);q={'role':'guard','source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'original_sheet':'production/cast_review_v1/sheets/guard.svg','original_sheet_sha256':'314da4fbd8e340e0d981b1e4559c0c15d63f32fa240755081b155599e8a63b8c','exact_palette':pal,'old_wrong_placket_retained_hidden':[o.name for o in old],'actual_fitted_meshes':report,'scope':'Original design three actual curved gold chest bands and two shoulder pieces fitted on the actual native torso, true support geometry and own armature weights. Neutral native body and self clearance only; no artistic/global motion approval.'};json.dump(q,open(OUT/'guard_armor_QA.json','w'),indent=2);print('guard',report,flush=True)
