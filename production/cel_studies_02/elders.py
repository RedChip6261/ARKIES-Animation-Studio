import json,sys,subprocess
tasks=[]
for k in sys.argv[1:]:
 f=('dev' if k=='devadatta' else k)+'.blend'
 tasks.append(dict(id=k,inputs=[f],outputs=['r2/'+k+str(i)+'.png' for i in range(8)]+['r2/'+k+'.blend'],argv=['bash','-c',f'blender -b {f} -t 3 --python-exit-code 1 -P family.py -- {k} >r2/{k}.log 2>&1']))
json.dump(dict(common_inputs=['family.py','elders.py','runtime/arkies.py','runtime/engine.py'],renderer_identity=subprocess.getoutput('blender -v; uname -m; sha256sum /usr/bin/blender'),shots=tasks),open('elder.json','w'))
subprocess.run(['python','runtime/arkies.py','elder.json','--workers','2'],check=True)
