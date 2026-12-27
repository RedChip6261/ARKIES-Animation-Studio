"""Targeted material/light recovery of exact saved S3 candidate, no original mesh transform/deformation."""
import bpy, pathlib, hashlib, json
from array import array
B=pathlib.Path(__file__).resolve().parents[1];s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def col(h):return (*[lin(int(h[i:i+2],16)/255) for i in (0,2,4)],1)
def fp():
 cache={};out={}
 for o in s.objects:
  if o.type!='MESH':continue
  d=o.data;key=d.as_pointer()
  if key not in cache:
   co=array('f',[0.0])*(len(d.vertices)*3);lo=array('i',[0])*len(d.loops);d.vertices.foreach_get('co',co);d.loops.foreach_get('vertex_index',lo);cache[key]=hashlib.sha256(co.tobytes()+lo.tobytes()).hexdigest()
  out[o.name]=(cache[key],tuple(round(q,8) for row in o.matrix_world for q in row))
 return out
before=fp();revised=[]
def adjust_material(source,name,colors,rough_range,metal=None,soot=False):
 m=source.copy();m.name=name;n=m.node_tree.nodes;l=m.node_tree.links
 bs=next(x for x in n if x.type=='BSDF_PRINCIPLED')
 for r in [x for x in n if x.type=='VALTORGB']:
  es=list(r.color_ramp.elements)
  for i,e in enumerate(es):e.color=col(colors[min(i,len(colors)-1)])
 for r in [x for x in n if x.type=='MAP_RANGE']:
  if r.outputs[0].is_linked and any(t.to_socket.name=='Roughness' for t in r.outputs[0].links):
   r.inputs['To Min'].default_value=rough_range[0];r.inputs['To Max'].default_value=rough_range[1]
 bs.inputs['Roughness'].default_value=sum(rough_range)/2
 if metal is not None:bs.inputs['Metallic'].default_value=metal
 if soot:
  # World-space darkening only on inner-fired clay; no image-level effect.
  prev=bs.inputs['Base Color'].links[0].from_socket if bs.inputs['Base Color'].is_linked else None
  if prev:
   for t in list(bs.inputs['Base Color'].links):l.remove(t)
   geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0])
   comb=n.new('ShaderNodeCombineXYZ');l.new(sep.outputs['X'],comb.inputs['X']);l.new(sep.outputs['Y'],comb.inputs['Y']);comb.inputs['Z'].default_value=0
   dist=n.new('ShaderNodeVectorMath');dist.operation='DISTANCE';l.new(comb.outputs[0],dist.inputs[0]);dist.inputs[1].default_value=(.105,-.695,0)
   mapr=n.new('ShaderNodeMapRange');l.new(dist.outputs['Value'],mapr.inputs[0]);mapr.inputs['From Min'].default_value=.10;mapr.inputs['From Max'].default_value=.24;mapr.inputs['To Min'].default_value=.48;mapr.inputs['To Max'].default_value=.0
   mix=n.new('ShaderNodeMixRGB');l.new(mapr.outputs[0],mix.inputs[0]);l.new(prev,mix.inputs[1]);mix.inputs[2].default_value=col('514238');l.new(mix.outputs[0],bs.inputs['Base Color'])
 return m
new_brass=None;new_clay=None
for name in ('S3 brass milk vessel','S3 fitted trembling brass lid'):
 o=bpy.data.objects[name]
 for slot in o.material_slots:
  if slot.material:
   if new_brass is None:new_brass=adjust_material(slot.material,'CZ S3 brass aged patina v2',('74582e','9b7e4a','b6a16d'),(.49,.65),.62)
   slot.link='OBJECT';slot.material=new_brass;revised.append(o.name)
for name in ('S3 clay stove left wall','S3 clay stove right wall','S3 clay stove back wall'):
 o=bpy.data.objects[name]
 for slot in o.material_slots:
  if slot.material:
   if new_clay is None:new_clay=adjust_material(slot.material,'CZ S3 fired clay smoky patina v2',('845337','a86d4c','b99168'),(.83,.93),0,True)
   slot.link='OBJECT';slot.material=new_clay;revised.append(o.name)
# Limit only actual practical light powers, no hidden objects/no compositing.
hearth=bpy.data.objects.get('S3 warm hearth bounce');old_hearth=hearth.data.energy;hearth.data.energy=1.15;hearth.data.color=(1,.58,.32)
dia=bpy.data.objects.get('Scene2 small warm diya glow');old_dia=dia.data.energy if dia else None
if dia:dia.data.energy=1.65
for o in s.objects:
 if o.type=='MESH' and o.name.startswith('S3 ember'):
  for slot in o.material_slots:
   if not slot.material or not slot.material.use_nodes:continue
   m=slot.material.copy();m.name='CZ S3 restrained '+o.name
   for n in m.node_tree.nodes:
    if n.type=='BSDF_PRINCIPLED' and n.inputs.get('Emission Strength'):n.inputs['Emission Strength'].default_value=min(1.15,n.inputs['Emission Strength'].default_value)
    if n.type=='EMISSION':n.inputs['Strength'].default_value=min(1.15,n.inputs['Strength'].default_value)
   slot.link='OBJECT';slot.material=m
assert before==fp(),'Original candidate mesh/transform changed unexpectedly'
s.use_nodes=False;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
cam=s.camera
# exact prior hero camera remains, same angle before/after.
out=B/'native'/'E002_S3_HearthMaterial_v2.png';s.render.filepath=str(out);bpy.ops.render.render(write_still=True)
report={'mesh_transform_records_unchanged':len(before),'revised_material_slots':revised,'hearth_light_energy_before':old_hearth,'hearth_light_energy_after':hearth.data.energy,'portrait_lamp_energy_before':old_dia,'portrait_lamp_energy_after':dia.data.energy if dia else None,'same_prior_hero_camera':{'location':list(cam.location),'lens':cam.data.lens},'render_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'status':'UNAPPROVED_MATERIAL_LOOKDEV_CANDIDATE'}
(B/'qa'/'E002_S3_HearthMaterial_QA.json').write_text(json.dumps(report,indent=2))
s.render.filepath='//review.png';bpy.ops.wm.save_as_mainfile(filepath=str(B/'native'/'E002_S3_HearthMaterial_CANDIDATE.blend'),compress=True)
