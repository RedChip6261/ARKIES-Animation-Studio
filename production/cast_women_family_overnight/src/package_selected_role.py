"""Create mobile-sized exact selected native proof archives with restore SHA
manifest. No user approval implied by successful packaging."""
from pathlib import Path
import json,hashlib,zipfile,sys
R=Path(__file__).resolve().parents[1];D=R/'delivery';D.mkdir(exist_ok=True);role=sys.argv[1];o=R/'output'/role;r=json.load(open(o/'native.json'));full=json.load(open(o/'full_static_QA.json'));assert full['geometry_sha']==r['geometrySHA'];fqa=json.load(open(o/'native_facial_QA.json'));assert fqa['base_geometry_sha']==r['geometrySHA'];tag=role.replace('_','-').title().replace('-','')
base=f'ARKIES_{sys.argv[2] if len(sys.argv)>2 else tag}'
files={
 'Native_Expression_Rig':[role+'_native_expression_rig.blend','native_blender_QA.json','native_facial_QA.json','full_static_QA.json','expression_QA.json'],
 'Exact_Source_Visual_Review':['geometry.npz','native.json','expression_targets.npz','four_view.jpg','face_views.jpg','expression_sheet.jpg','acting_portrait.jpg','hand_detail_sheet.jpg','native_45.png','full_static_QA.json','native_blender_QA.json','native_facial_QA.json','expression_QA.json','ovm_body_final_QA.json','three_buffer_QA.json'],
 'GLTF_Review':[role+'.glb','three_buffer_QA.json','four_view.jpg']}
if (o/(role+'_reach_diagnostic.blend')).exists() and (o/'reach_diagnostic_preview.mp4').exists():files['48frame_Native_Reach_Test']=[role+'_reach_diagnostic.blend','reach_diagnostic_preview.mp4','reach_diagnostic_contact.jpg','reach_diagnostic_QA.json','reach_diagnostic_encoding_QA.json']
if (o/(role+'_hand_motion_0p22.blend')).exists() and (o/'hand_motion_0p22_preview.mp4').exists():files['24frame_Native_Hand_Test']=[role+'_hand_motion_0p22.blend','hand_motion_0p22_preview.mp4','hand_motion_0p22_contact.jpg','hand_motion_0p22_QA.json','hand_motion_encoding_QA.json']
# Include exact role-specific measured correction evidence, not failed interim logs.
files['Exact_Source_Visual_Review'] += ['pinna_reconstruction_QA.json','beard_rooted_QA.json','blink_anatomical_QA.json','hand_support_QA.json','reach_reweight_QA.json','reach_torso_reweight_QA.json','connected_wrap_QA.json','connected_sari_native_weights_QA.json','connected_wrap_native_weights_QA.json','three_cpp_bridge_QA.json','ovm_selected_native_QA.json','ovm_left_pinna_QA.json','ovm_right_pinna_QA.json','reach_diagnostic_QA.json','three_cpp_bridge_four_view.jpg']
files['Exact_Source_Visual_Review'] += [p.name for p in o.glob('*repair*QA.json')]+[p.name for p in o.glob('*repair.json')]+[p.name for p in o.glob('*attachment_QA.json')]+[p.name for p in o.glob('*fit_QA.json')]+[p.name for p in o.glob('*tension_QA.json')]+[p.name for p in o.glob('*strap_QA.json')]+[p.name for p in o.glob('body_self_contact_QA.json')]
for k,l in files.items():files[k]=sorted(set(x for x in l if (o/x).exists()))
manifest={n:{'bytes':(o/n).stat().st_size,'sha256':hashlib.sha256((o/n).read_bytes()).hexdigest()}for l in files.values()for n in l};meta={'role':role,'exact_selected_geometry_sha':r['geometrySHA'],'body_wardrobe_static_raw_self':sum(full['body_and_wardrobe_self_nonadjacent'].values()),'body_wardrobe_static_raw_cross':sum(full['body_and_wardrobe_raw_cross_pairs'].values()),'user_visual_approval':False,'full_dynamic_approval':False,'files':manifest};mp=D/(base+'_exact_manifest.json');mp.write_text(json.dumps(meta,indent=2));deliver=[]
for k,ls in files.items():
 path=D/(base+'_'+k+'.zip')
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=8)as z:
  for n in ls:z.write(o/n,role+'/'+n)
  z.write(mp,mp.name)
 with zipfile.ZipFile(path)as z:assert z.testzip()is None
 if path.stat().st_size<4_950_000:deliver.append(path)
 else:
  # Split validated archive only, with exact original SHA and reassembly script.
  # Each part is a zip containing one 4 MB-or-smaller raw chunk. The original
  # complete zip stays in scratch for Git/local restore and verification.
  data=path.read_bytes();size=4_200_000;parts=[];fullsha=hashlib.sha256(data).hexdigest()
  for i in range(0,len(data),size):
   chunk=data[i:i+size];n=i//size+1;pn=path.stem+f'.part{n:02}';parts.append((pn,chunk))
  rebuild='''import hashlib,pathlib\np=pathlib.Path(__file__).resolve().parent\nparts=sorted(p.glob("'''+path.stem+'''.part*"))\nb=b"".join(q.read_bytes() for q in parts)\nassert hashlib.sha256(b).hexdigest()=="'''+fullsha+'''"\n(p/"'''+path.name+'''").write_bytes(b)\nprint("Verified original archive restored")\n'''
  info=json.dumps({'archive':path.name,'bytes':len(data),'sha256':fullsha,'parts':[{'name':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}for n,b in parts]},indent=2)
  for i,(pn,chunk)in enumerate(parts):
   partpath=D/(path.stem+f'_Part{i+1:02}.zip')
   with zipfile.ZipFile(partpath,'w',zipfile.ZIP_STORED)as z:z.writestr(pn,chunk);z.writestr('manifest.json',info);z.writestr('RESTORE.py',rebuild)
   assert partpath.stat().st_size<4_950_000;deliver.append(partpath)
  assert b''.join(x[1]for x in parts)==data
out={'role':role,'deliverables':[{'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in deliver]};(D/(base+'_delivery_list.json')).write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
