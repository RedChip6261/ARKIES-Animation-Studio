import json,sys
r=json.load(open(sys.argv[1]))
with open(sys.argv[2],'w')as f:
 for a in r['frames_data']:
  l=a['feet']['l'];rr=a['feet']['r'];kL=l['hip'][1]-l['knee'][1];kR=rr['hip'][1]-rr['knee'][1]
  f.write(' '.join(str(x)for x in (a['time'],kL,kR,(l['hip'][0]+rr['hip'][0])/2,(l['hip'][2]+rr['hip'][2])/2,int(l['plant']),int(rr['plant'])))+'\n')
