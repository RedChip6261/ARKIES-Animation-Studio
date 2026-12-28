import sys,json,subprocess
names='lakshmi ila tata karthik'.split()
tasks=[]
for k in names:
 tasks.append(dict(id='cel03_'+k,inputs=['r2/'+k+'.blend'],outputs=['r3/'+k+'.blend']+['r3/'+k+str(i)+'.png' for i in range(7)],argv=['bash','-ec',f'blender -b r2/{k}.blend -t 4 --python-exit-code 1 -P correct.py -- {k} > r3/{k}.log 2>&1']))
json.dump(dict(common_inputs=['correct.py','v3.py','runtime/arkies.py','runtime/engine.py'],renderer_identity=subprocess.getoutput('blender -v; sha256sum /usr/bin/blender'),shots=tasks),open('cel03.json','w'))
subprocess.run(['python','runtime/arkies.py','cel03.json','--workers','2'],check=True)
