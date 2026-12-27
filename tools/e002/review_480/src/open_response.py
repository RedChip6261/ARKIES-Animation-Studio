"""Sample a saved performance layer without rebuilding its actions."""
import runpy,sys
from pathlib import Path
sys.argv=['cache_native.py','--']
cache=runpy.run_path('src/cache_native.py')['cache']
state=cache.__globals__
state['sources']['response']='assets/response.blend'
state['keyframes']=lambda name:sorted(set(range(565,1201,3))|{1200,780,836,850,960,1008,1105})
state['__file__']='src/response.py'
cache('response')
