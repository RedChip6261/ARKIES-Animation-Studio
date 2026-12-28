import json,glob,os
for k in 'lakshmi ila tata karthik'.split():
 a=json.load(open('r3/'+k+'.json'));print(k,[(n,[r[n] for r in a.values()]) for n in a['1'] if any(r[n] for r in a.values())])
