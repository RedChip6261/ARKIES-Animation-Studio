"""Create only additive art-study archives, no old selected asset overwrite."""
from pathlib import Path
import zipfile,hashlib,json,sys
R=Path(__file__).resolve().parents[1];D=R/'delivery';D.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
deliver=[]
def pack(name,files):
 p=D/(name+'.zip');manifest={str(k):{'sha256':sha(v),'bytes':v.stat().st_size}for k,v in files.items()}
 with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for key,v in files.items():z.write(v,key)
  z.writestr('EXACT_ART_STUDY_MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
 if p.stat().st_size<4950000:deliver.append(p);return
 data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();chunks=[data[i:i+4200000]for i in range(0,len(data),4200000)]
 names=[name+f'.part{i+1:02}'for i in range(len(chunks))]
 restore='import pathlib,hashlib\np=pathlib.Path(__file__).resolve().parent\nb=b"".join((p/n).read_bytes() for n in '+repr(names)+')\nassert hashlib.sha256(b).hexdigest()=='+repr(digest)+'\n(p/'+repr(p.name)+').write_bytes(b)\n'
 meta=dict(archive=p.name,sha256=digest,bytes=len(data),parts=[dict(name=n,sha256=hashlib.sha256(c).hexdigest(),bytes=len(c))for n,c in zip(names,chunks)])
 for i,(n,c) in enumerate(zip(names,chunks)):
  q=D/(name+f'_Part{i+1:02}.zip')
  with zipfile.ZipFile(q,'w',zipfile.ZIP_STORED) as z:z.writestr(n,c);z.writestr('manifest.json',json.dumps(meta,indent=2));z.writestr('RESTORE.py',restore)
  assert q.stat().st_size<4950000;deliver.append(q)
 assert b''.join(chunks)==data
for role in ['ila_art_style_trial_v3','tata_art_style_trial']:
 o=R/'output'/role;r=json.load(open(o/'native.json'));files=['geometry.npz','native.json','expression_targets.npz',role+'_native.blend',role+'_native_expression_rig.blend',role+'.glb','native_blender_QA.json','native_facial_QA.json','art_face_QA.json','art_native_preserved_rig_QA.json','full_static_QA.json','three_cpp_bridge_QA.json','ovm_selected_native_QA.json']
 assert json.load(open(o/'native_facial_QA.json'))['base_geometry_sha']==r['geometrySHA']
 pack('ARKIES_ArtTrial_'+role+'_ExactSource',{role+'/'+k:o/k for k in files})
 # native animated source + actual evaluated frame report/encoded output
 files=['reach_diagnostic_QA.json','reach_diagnostic_contact.jpg','reach_diagnostic_preview.mp4',role+'_reach_diagnostic.blend','hand_motion_0p22_QA.json','hand_motion_0p22_contact.jpg','hand_motion_0p22_preview.mp4',role+'_hand_motion_0p22.blend','native_blink_motion_QA.json','native_blink_motion_contact.jpg','native_blink_motion_preview.mp4',role+'_native_blink_motion.blend']
 pack('ARKIES_ArtTrial_'+role+'_NativeMotion',{role+'/'+k:o/k for k in files})
p=R/'proof_final/art_recovery_study';files={k.name:k for k in p.iterdir()if k.is_file()};pack('ARKIES_ArtTrial_Comparison_Review',files)
out=[dict(name=p.name,bytes=p.stat().st_size,sha256=sha(p))for p in deliver];(D/'ARKIES_ArtTrial_Delivery_List.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
