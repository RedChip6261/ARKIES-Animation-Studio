import bpy, importlib, sys, pathlib, json, hashlib, math
D=pathlib.Path(__file__).resolve().parent
pkg=next(n for n in bpy.context.preferences.addons.keys() if n.endswith(".mpfb"))
H=importlib.import_module(pkg+".services.humanservice").HumanService
T=importlib.import_module(pkg+".services.targetservice").TargetService
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
m=T.get_default_macro_info_dict()
m["age"]=1.0;m["gender"]=0.0;m["weight"]=.48;m["muscle"]=.42
m["race"]={"asian":.55,"caucasian":.30,"african":.15}
h=H.create_human(mask_helpers=True,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=.1,macro_detail_dict=m)
h.name="MPFB2 independent elderly female morphology probe — not character design"
rig=H.add_builtin_rig(h,"default",import_weights=True)
weights=sum(bool(v.groups) for v in h.data.vertices)
finger=[b.name for b in rig.data.bones if any(s in b.name.lower() for s in ("finger","thumb","index","ring","pinky"))]
sks=list(h.data.shape_keys.key_blocks) if h.data.shape_keys else []
out=D/"MPFB2_Independent_Elder_Morph_Rig_PROBE.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
r={"package":pkg,"blender":bpy.app.version_string,"mode":"native connected elderly female source, no character approval","vertices":len(h.data.vertices),"faces":len(h.data.polygons),"age":m['age'],"morphs":len(sks),"bones":len(rig.data.bones),"finger_named_bones":finger,"vertex_groups":len(h.vertex_groups),"weighted_vertices_any_group":weights,"armature_modifiers":[x.name for x in h.modifiers if x.type=="ARMATURE"],"source_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"production_ready":False}
(D/"MPFB2_TEST_REPORT.json").write_text(json.dumps(r,indent=2))
print("NATIVE_MPFDB2_SUCCESS",r,flush=True)
