import bpy as b, math, json
from mathutils import Vector, Matrix
from pathlib import Path
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent
s=b.context.scene; O=b.data.objects
data=json.loads((ROOT/'s2_terminal_state.json').read_text())
rigs=[O[n] for n in data['rigs']]
# Direct FCurve update avoids thousands of expensive context keyframe operations.
def ease(v):return v*v*(3-2*v)
def fcurves(o):return {(c.data_path,c.array_index):c for c in o.animation_data.action.fcurves}
def set_val(c,f,value):
 for k in c.keyframe_points:
  if abs(k.co.x-f)<1e-5:k.co.y=value;return
 c.keyframe_points.insert(f,value,options={'FAST'})
frames=list(range(1,44,4))+[43]
for r in rigs:
 curves=fcurves(r)
 for p in r.pose.bones:
  initial=Matrix(data['rigs'][r.name][p.name]['basis']);ip,iq,iz=initial.decompose()
  base='pose.bones["'+p.name+'"].'
  paths={'location':3,'rotation_quaternion':4,'scale':3}
  source={f:{prop:[curves[(base+prop,i)].evaluate(f) for i in range(n)] for prop,n in paths.items()} for f in frames}
  from mathutils import Quaternion
  for f in frames:
   t=ease((f-1)/42);now=source[f]
   loc=ip.lerp(Vector(now['location']),t);rot=iq.slerp(Quaternion(now['rotation_quaternion']),t);scale=iz.lerp(Vector(now['scale']),t)
   # Keep quaternion sign consistent with source keys.
   if rot.dot(Quaternion(now['rotation_quaternion']))<0:rot.negate()
   for prop,v in [('location',loc),('rotation_quaternion',rot),('scale',scale)]:
    for i,value in enumerate(v):set_val(curves[(base+prop,i)],f,value)
 for c in curves.values():c.update()
 print('direct pose curve blend',r.name,flush=True)
# exact cup world matrix on opening; unique parent FarHand maintained with fixed local relative grip
s.frame_set(1);b.context.view_layer.update()
cup=O['Buttermilk cup'];cup.matrix_world=Matrix(data['cup']['Buttermilk cup']['world']);b.context.view_layer.update()
# no cup loc/rot keys in old source? record exact local constant if needed
if cup.animation_data and cup.animation_data.action:
 print('cup action',[(c.data_path,len(c.keyframe_points)) for c in cup.animation_data.action.fcurves])
 for c in list(cup.animation_data.action.fcurves):
  if c.data_path in ('location','rotation_euler','rotation_quaternion','scale'):cup.animation_data.action.fcurves.remove(c)
milk=O['Buttermilk inside cup'];milk.matrix_world=Matrix(data['cup']['Buttermilk inside cup']['world']);b.context.view_layer.update()
# Existing face and garment correction channels left untouched except exact shared pose state at cut.
# Measured safe non-contact tending gesture with fixed forearm length: nine keys and no concealed touch.
a=O['Lakshmi armature'];p=a.pose.bones['l-forearm'];curves=fcurves(a);base='pose.bones["l-forearm"].'
gesture_frames=[45,57,73,89,113,137,153,177,197,217]
states={}
for f in gesture_frames:
 s.frame_set(f);b.context.view_layer.update()
 if f<89:w=ease((f-45)/44)
 elif f<=153:w=1
 else:w=1-ease((f-153)/64)
 d=(p.tail-p.head);wanted=Vector((-.10,-.18,.07+.007*math.sin((f-89)*.075)))
 q=d.rotation_difference(wanted);old=p.matrix.copy();rot=old.to_quaternion()
 new=rot.slerp(q@rot,w).to_matrix().to_4x4();new.translation=old.translation
 p.matrix=new;b.context.view_layer.update()
 states[f]=p.matrix_basis.copy().decompose()
 print('stove pose sampled',f,flush=True)
for prop,n,j in [('location',3,0),('rotation_quaternion',4,1),('scale',3,2)]:
 for i in range(n):
  c=curves[(base+prop,i)]
  for k in list(c.keyframe_points):
   if 45<k.co.x<217:c.keyframe_points.remove(k,fast=True)
  for f,state in states.items():set_val(c,f,state[j][i])
  c.update()
# Light & material correction. Restrict reduction to stove-specific slots, preserve character lighting.
light=O['S3 warm hearth bounce'];light.data.energy=1.7; light.data.shadow_soft_size=.085
for matname,base,rough,em in [
 ('S3 coal ember',(.19,.055,.016,1),.8,.15),
 ('S3 hearth lime mortar',(.16,.092,.055,1),.92,0),
 ('S3 terracotta stove • matte',(.20,.062,.028,1),.9,0),
 ('S3 worn brass',(.31,.155,.055,1),.48,0)]:
 mat=b.data.materials[matname];mat.diffuse_color=base; bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=base;bs.inputs['Roughness'].default_value=rough;bs.inputs['Emission Strength'].default_value=em
# Slight material variation in hearth plaster, low scale microscopic surface not noisy speckle.
mat=b.data.materials['S3 hearth lime mortar'];nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=42;noise.inputs['Detail'].default_value=2
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.004;nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
# Reframe as actual cinematic coverage, with a wide two-shot retaining hand/cup/actor full poses; lid insert genuine object view.
def camera(name,pos,target,lens):
 c=O[name];c.location=Vector(pos);c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens
camera('S3_01 lid tremble insert',(.47,-1.43,1.43),(.105,-.695,.84),49)
camera('S3_02 doorway two shot',(-.63,-2.18,1.40),(-.11,-.23,.83),34)
camera('S3_03 Krishna waits without sip',(-.83,-1.70,1.30),(-.24,-.24,1.03),39)
camera('S3_04 bubbling lid',(.45,-1.42,1.39),(.105,-.695,.87),54)
s.frame_set(1);b.context.view_layer.update()
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100
b.ops.wm.save_as_mainfile(filepath=str(ROOT/'E002_S3_Opening_Seam_Stove_V2_Candidate.blend'))
# Actual sampled checks. Scope opening modified actions and unchanged later frame.
def geo(o):
 d=b.context.evaluated_depsgraph_get(); obj=o.evaluated_get(d);me=obj.to_mesh();me.calc_loop_triangles();vs=[obj.matrix_world@v.co for v in me.vertices];fs=[tuple(t.vertices) for t in me.loop_triangles];obj.to_mesh_clear();return vs,fs
def tree(o):return BVHTree.FromPolygons(*geo(o),all_triangles=True)
def count(a,b):return len(a.overlap(b))
skin_name='Lakshmi master collision reference • full unmasked skin';cloth_names=['Lakshmi connected fitted blouse','Lakshmi continuous woven saree ribbon'];hero_name='E002 / 008 • animated geometry'
def mat_diff(obs,tar):
 x=obs;y=Matrix(tar);return {'translation_mm':(x.translation-y.translation).length*1000,'rotation_deg':math.degrees(x.to_quaternion().rotation_difference(y.to_quaternion()).angle)}
log={'source':'E002_S3_Opening_Seam_Stove_V2_Candidate.blend','exact_cut':{},'samples':[],'approved':False,'gesture':'Noncontact approach only; no physical touch is claimed'}
s.frame_set(1);b.context.view_layer.update()
for r in rigs:
 log['exact_cut'][r.name]={n:mat_diff(r.matrix_world@r.pose.bones[n].matrix,v['world']) for n,v in data['rigs'][r.name].items()}
for k in ['Buttermilk cup','Buttermilk inside cup']:log['exact_cut'][k]=mat_diff(O[k].matrix_world,data['cup'][k]['world'])
for f in [1,9,17,25,33,43,57,73,89,105,125,153,181,205,221,273]:
 s.frame_set(f);b.context.view_layer.update();skin=tree(O[skin_name]);a,bh=[tree(O[n]) for n in cloth_names];hero=tree(O[hero_name]);cu=tree(cup)
 pot=tree(O['S3 brass milk vessel']);lid=tree(O['S3 fitted trembling brass lid']);knob=tree(O['S3 lid turned lifting knob'])
 result={'frame':f,'skin_blouse':count(skin,a),'skin_saree':count(skin,bh),'skin_hero':count(skin,hero),'skin_cup':count(skin,cu),'skin_pot':count(skin,pot),'skin_lid':count(skin,lid),'skin_knob':count(skin,knob),'cloth_hero':count(a,hero)+count(bh,hero),'hero_pot_lid':count(hero,pot)+count(hero,lid)}
 log['samples'].append(result);print(result,flush=True)
 (ROOT/'opening_seam_QA.json').write_text(json.dumps(log,indent=2))
print('finished',flush=True)
