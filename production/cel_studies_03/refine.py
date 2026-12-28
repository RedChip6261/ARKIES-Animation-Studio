import json,subprocess
task=json.load(open('cel03.json'));task['shots']=task['shots'][:1];t=task['shots'][0]
t['id']='waist03';task['common_inputs']+=['rescue.py','refine.py']
t['argv'][-1]=t['argv'][-1].replace('correct.py','rescue.py').replace('> r3','> refine/r3');t['outputs']=['refine/'+p for p in t['outputs']]
json.dump(task,open('refine.json','w'))
subprocess.run(['python','runtime/arkies.py','refine.json'],check=True)
