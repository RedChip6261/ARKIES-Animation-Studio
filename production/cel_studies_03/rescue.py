import os,sys
code=open('correct.py').read().replace('if i in [12,13]:','if i in [12,13]:').replace(' delta=a-arr',''' if L and i in [12,13]:
  w=bell(z-.905,.092)*smooth((y-.01)/.07)*smooth((-x-.065)/.046)
  a[:,0]-=.024*w
  a[:,1]+=.017*w
 delta=a-arr''').replace('(1,-m*.28,0)','(-1 if L else 1,-m*.28,0)')
os.chdir('refine')
exec(code)
