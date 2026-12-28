import json,subprocess
v=json.load(open('motion.json'))
s=next(x for x in v['shots'] if x['id']=='move_lakshmi')
v['shots']=[s]
s['id']='refine_move_lakshmi'
s['inputs']=['final/r3/lakshmi.blend']
s['argv'][-1]=s['argv'][-1].replace('-b r3/', '-b final/r3/').replace('animate.py','animate_lakshmi.py')
v['common_inputs']+=['motion_lakshmi.py','animate_lakshmi.py']
s['outputs']=['final/r3/lakshmi.mp4']
json.dump(v,open('finalmotion.json','w'))
subprocess.run(['python','runtime/arkies.py','finalmotion.json'],check=True)
