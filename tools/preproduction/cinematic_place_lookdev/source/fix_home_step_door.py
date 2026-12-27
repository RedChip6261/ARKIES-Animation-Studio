"""Correct visible stage-like domestic family step/door without touching locked native E002."""
import bpy, json, pathlib, hashlib
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];R=B/'families/home';M=B.parent/'places_recovery/generated/metadata';qa=json.loads((R/'QA.json').read_text());d=json.loads((M/(qa['representative_occurrence']+'_Place.json')).read_text())
s=bpy.context.scene
meshdata=json.loads((R/'ThreeMesh.json').read_text())
# preserve model before targeted draft-only correction.
old_groups=[m for m in meshdata['meshes'] if m['group'].startswith(('P02 Rear wall','P03 Door','P04 Step seat'))]
assert old_groups
palette={}
for o in list(s.objects):
 if o.name.startswith(('P02 Rear wall','P03 Door','P04 Step seat')):
  for slot in o.material_slots:
   if slot.material:palette[slot.material.name.split(' | ')[-1]]=slot.material
  bpy.data.objects.remove(o,do_unlink=True)
for key in ('plaster','wood','wood_hi','stone','stone_dark'):
 if key not in palette:
  mat=bpy.data.materials.get('Place PBR | '+key)
  if mat:palette[key]=mat
assert 'plaster' in palette and 'wood' in palette and 'stone' in palette,palette.keys()
meshdata['meshes']=[m for m in meshdata['meshes'] if m not in old_groups]
new_groups={}
def box(group,m,x,y,z,w,dd,h):
 if min(w,dd,h)<=.001:return
 v=[(x+i*w/2,y+j*dd/2,z+k*h) for k in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 key=group+' | '+m;verts,fs=new_groups.setdefault(key,[[],[]]);off=len(verts);verts+=v;fs += [tuple(i+off for i in p) for p in faces]
f={i['id']:i for i in d['layout']['features']};wall=f['P02'];door=f['P03'];step=f['P04'];ver=f['P01']
wx=wall['x']+wall['w']/2-6;wy=4-wall['y']-wall['h']/2;ww=wall['w'];wd=wall['h'];wh=wall['height']
cx=door['x']+door['w']/2-6;floor=ver['height'];dw=min(1.25,door['w']*.79);dh=min(1.78,wh-floor-.10)
L=wx-ww/2;Rr=wx+ww/2;left=cx-dw/2;right=cx+dw/2
box('P02 Rear wall reconstructed opening','plaster',(L+left)/2,wy,0,left-L,wd,wh);box('P02 Rear wall reconstructed opening','plaster',(right+Rr)/2,wy,0,Rr-right,wd,wh)
box('P02 Rear wall reconstructed opening','plaster',cx,wy,0,dw,wd,floor)
box('P02 Rear wall reconstructed opening','plaster',cx,wy,floor+dh,dw,wd,wh-floor-dh)
box('P02 Rear wall reconstructed opening','stone_dark',wx,wy,0,ww,wd+.03,.18)
box('P02 Rear wall reconstructed opening','wood_hi',wx,wy,wh-.07,ww,wd+.055,.07)
# True recess door from veranda floor; no cabinet in front. Wooden plank face lies behind wall front opening.
front=wy-wd/2
box('P03 Door recess','wood',cx,wy+.11,floor,dw-.12,.08,dh-.06)
for sign in (-1,1):box('P03 Door jamb','wood_hi',cx+sign*(dw/2-.035),front-.025,floor,.10,.12,dh)
box('P03 Door lintel','wood_hi',cx,front-.025,floor+dh-.11,dw+.08,.12,.11)
for j in range(1,7):box('P03 Door planks','wood_hi',cx-dw/2+j*dw/7,wy+.055,floor+.02,.022,.02,dh-.10)
box('P03 Door knob','wood_hi',cx+dw*.30,wy+.045,floor+.88,.05,.06,.075)
box('P03 Threshold','stone',cx,front-.17,floor-.035,dw+.10,.36,.055)
sx=step['x']+step['w']/2-6;sy=4-step['y']-step['h']/2
# Solid actual masonry step from ground to exact preflight .2 m height, no furniture legs.
box('P04 Step seat solid masonry','stone',sx,sy,0,step['w'],step['h'],step['height'])
for key,(verts,faces) in new_groups.items():
 m=key.split(' | ')[-1];mesh=bpy.data.meshes.new(key);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(key,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(palette.get(m,palette['stone']))
 mod=o.modifiers.new('Weathered masonry edge','BEVEL');mod.width=.009;mod.segments=2;mod.limit_method='ANGLE'
 tri=[]
 for p in faces:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 c=palette.get(m,palette['stone']).diffuse_color
 meshdata['meshes'].append({'group':key,'material':m,'color':[round(v,4) for v in c[:3]],'vertices_mm':[round(q*1000) for xyz in verts for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')))
s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True
bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']='Visual QA corrected prior leg-supported step to solid exact 0.20m masonry, reconstructed proper doorway opening/threshold/recess from veranda floor rather than short pasted cabinet. Native E002 exact sources untouched.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True)
print('HOME_TARGETED_FIX',qa['correction'],flush=True)
