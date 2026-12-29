"""Run each independent native rig on an authored scaled gait. Report
actual representative overlap evidence, never substitute a role or hide failure."""
import json,sys,subprocess,pathlib,hashlib,traceback
scripts=pathlib.Path(__file__).resolve().parent
group,source,out,blender=sys.argv[1:];source=pathlib.Path(source).resolve();out=pathlib.Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
groups=json.load(open(scripts/'native_motion_groups.json'));spec=next(x for x in groups if x['group']==group)
summary=[]
for r in spec['roles']:
 name=r['role'];d=out/name;d.mkdir(exist_ok=True);p=source/r['path'];row={'role':name,'source_path':r['path']}
 try:
  actual=hashlib.sha256(p.read_bytes()).hexdigest();row['source_sha256']=actual
  if r['expected_sha']:assert actual==r['expected_sha'],(name,'source hash mismatch')
  for script,src,dest in [('generic_native_ik_walk.py',p,d/'walk.blend'),('generic_garment_walk_audit.py',d/'walk.blend',d/'gait_qa.json')]:
   x=subprocess.run([blender,'-b',str(src),'-t','4','-P',str(scripts/script),'--',str(dest)],capture_output=True,text=True);(d/(script+'.log')).write_text(x.stdout+'\n'+x.stderr)
   assert x.returncode==0 and dest.exists(),(name,script,(x.stdout+x.stderr)[-1000:])
  ik=json.load(open(d/'walk.json'));q=json.load(open(d/'gait_qa.json'));assert len(q['frames'])==49
  row.update({'status':'measured','gait':ik['metrics'],'poses':len(q['frames']),'body_clear_poses':sum(x['primary_body_pairs']==0 for x in q['frames']),'self_clear_poses':sum(x['primary_self_pairs']==0 for x in q['frames']),'max_primary_body_pairs':max(x['primary_body_pairs']for x in q['frames']),'max_primary_self_pairs':max(x['primary_self_pairs']for x in q['frames']),'max_primary_layer_pairs':max(x['primary_between_pairs']for x in q['frames']),'primary_meshes':q['primary_cloth_names']})
 except Exception as exc:
  row.update({'status':'failed','error':str(exc)});(d/'error.txt').write_text(traceback.format_exc())
 summary.append(row);print(json.dumps(row),flush=True)
(out/'summary.json').write_text(json.dumps({'group':group,'roles':summary,'scope':'actual native gait diagnosis, not aesthetic approval'},indent=2))
