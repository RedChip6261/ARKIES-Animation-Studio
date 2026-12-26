"""Resolve S2/S3 portrait continuity and kitchen hearth staging in an isolated scene.
Reuse exact native Scene2 prop constructors or source objects; no duplicated portrait.
"""
import bpy,math,json,sys,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;A=P.parent;s=bpy.context.scene
# Remove only temporary S3 wall portrait and frame from the candidate, never alter reference source.
for o in list(s.objects):
 if o.name.startswith(('S3 portrait','S3 original father portrait')):bpy.data.objects.remove(o,do_unlink=True)
S2=A/'scene2_native_source';p2=S2/'E002_Scene2_Portrait_Contact_CANDIDATE.blend';p2=p2 if p2.exists()else S2/'E002_Scene2_Portrait_Narrative_Source_CANDIDATE.blend'
if p2.exists():
 with bpy.data.libraries.load(str(p2),link=False) as (src,dst):dst.objects=[n for n in src.objects if n.startswith(('Scene2 heirloom portrait','Scene2 shrine','Scene2 father shrine','Scene2 father portrait','Scene2 teak frame','Exact inherited father portrait painting','Candidate painted father hand','Portrait finger brush line','Original-style sleeve edge','Portrait wooden rear stay','Scene2 small clay diya','Scene2 diya oil','Scene2 small wick flame','Scene2 small warm diya glow'))]
 for o in dst.objects:
  if o and o.name not in s.objects:s.collection.objects.link(o)
 s.frame_set(1200);bpy.context.view_layer.update();root=bpy.data.objects['Scene2 father shrine frame pivot'];mw=root.matrix_world.copy()
 if root.animation_data and root.animation_data.action:root.animation_data.action.use_fake_user=True;root.animation_data_clear()
 root.matrix_world=mw;mode='exact appended S2 final candidate props from '+p2.name
else:
 # Exact same sibling-authored native constructors and packed original portrait.
 src=(S2/'build_scene2_native.py').read_text();a=src.index('def mat(n,c,rough=.85,metal=0):');b=src.index('# Native actor comparisons',a)
 saveP=P;P=S2;exec(src[a:b]);P=saveP;mode='same exact S2 source constructors + initial pivot; final straightened pivot pending'
# Keep hearth beside same shrine. Shift only new S3 physical kitchen cluster and insert camera together.
dx=-.30;prefixes=('S3 plastered support','S3 clay stove','S3 soot recess','S3 brass milk vessel','S3 fitted trembling','S3 milk surface inside','S3 ember','S3 milk bubble','S3 warm hearth bounce')
for o in s.objects:
 if o.parent is not None or not o.name.startswith(prefixes):continue
 if o.animation_data and o.animation_data.action:
  fc=o.animation_data.action.fcurves.find('location',index=0)
  if fc:
   for kp in fc.keyframe_points:kp.co.y+=dx;kp.handle_left.y+=dx;kp.handle_right.y+=dx
  else:o.location.x+=dx
 else:o.location.x+=dx
for o in s.objects:
 if o.type=='CAMERA' and o.name.startswith(('S3_01','S3_04')):
  if o.animation_data and o.animation_data.action:
   fc=o.animation_data.action.fcurves.find('location',index=0)
   if fc:
    for kp in fc.keyframe_points:kp.co.y+=dx;kp.handle_left.y+=dx;kp.handle_right.y+=dx
   else:o.location.x+=dx
  else:o.location.x+=dx
# Intentional portrait glance includes face, held cup and shrine as common geography.
c=bpy.data.objects['S3_12 portrait glance'];c.location=(.98,-1.72,1.34);t=Vector((.08,-.24,1.05));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=29
# Keep tearline original source (no fake particle); only enable after elder turns away.
tear=bpy.data.objects.get('Lakshmi final cheek tearline')
if tear:
 if tear.animation_data and tear.animation_data.action:tear.animation_data.action.use_fake_user=True;tear.animation_data_clear()
 for f,b in [(1,True),(886,True),(887,False),(950,False),(951,True),(1200,True)]:tear.hide_render=b;tear.keyframe_insert('hide_render',frame=f)
 if tear.animation_data and tear.animation_data.action:
  for fc in tear.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Physical source placement verification occurs in sample QA, no claim scene completion here.
s['S2_portrait_continuity']=mode;s['scope']='Scene3 native layout candidate; actual hair contact and emotional acting remain acceptance gates; resources as source references.'
(P/'scene3_layout_note.json').write_text(json.dumps({'portrait':mode,'stove_shift_x_m':dx,'source_base':Path(bpy.data.filepath).name,'tearline':'existing source object enabled only after 136.916s; visual contact pending'},indent=2))
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_S3_Kitchen_Layout_Candidate.blend'),compress=True);print('S3_LAYOUT_SAVED',mode,flush=True)
