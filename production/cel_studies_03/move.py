import json,subprocess
tasks=[]
for k in 'ila tata lakshmi karthik'.split():
 tasks.append(dict(id='move_'+k,inputs=['r3/'+k+'.blend'],outputs=['r3/'+k+'.mp4'],argv=['bash','-ec',f'blender -b r3/{k}.blend -t 4 --python-exit-code 1 -P animate.py -- {k} > r3/{k}.anim 2>&1']))
json.dump(dict(common_inputs=['animate.py','motion.cpp','raster.so','move.py','runtime/arkies.py','runtime/engine.py'],renderer_identity=subprocess.getoutput('sha256sum /usr/bin/blender /usr/bin/ffmpeg'),shots=tasks),open('motion.json','w'))
subprocess.run(['python','runtime/arkies.py','motion.json','--workers','2'],check=True)
