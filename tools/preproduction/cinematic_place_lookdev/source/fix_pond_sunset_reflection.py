"""Tone down actual blown pond reflection after sunset lookdev without post-processing."""
import bpy,json,pathlib,hashlib
B=pathlib.Path(__file__).resolve().parents[1];R=B/'families/pond';qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene
ob=s.objects.get('Sunset low warm rim');assert ob and ob.type=='LIGHT';before=ob.data.energy;ob.data.energy=295;ob.data.size=5.4
m=bpy.data.materials.get('Place PBR | water');assert m
bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Roughness'].default_value=.28;bs.inputs['Coat Weight'].default_value=.08;bs.inputs['Specular IOR Level'].default_value=.19
s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']+=' Visual QA rejected blown white specular patch from warm rim; actual light power reduced 730→295, larger source and rougher less-coated water material. No geometry altered or post-processing.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('POND_REFLECTION_FIX',before,ob.data.energy,flush=True)
