from form import *
import scipy.sparse as sp
rig=json.load(open('work/rig.json'))
def pose():
 tr={};new={}
 for key,(a,b,parent,z) in rig.items():
  a=np.array(a);b=np.array(b);z=np.array(z);side=1 if key[0]=='l' else -1
  adj,offset=tr.get(parent,(np.eye(3),0));c=adj@a+offset
  R=adj;d=adj@(b-a)
  if key[1]=='-':
   name=key[2:]
   if name=='upper_arm':R=rotation(d,[side*.080,-.019,-.191])@adj
   if name=='forearm':R=rotation(d,[side*.044,-.072 if side==1 else -.107,-.187])@adj
   if name=='hand':R=rotation(d,[side*.001,-.029,-.089])@adj
   if name.startswith("finger-"):
    f,h=map(int,name.split('-')[1:])
    if f==1:extra=rotate([1,0,0],.09 if h==1 else .023)
    else:extra=rotate([0,1,0],-side*([.0,.0,.105,.124,.177,.147][f] if h>1 else .012))@rotate([1,0,0],(.073*(3.24-f)) if h==1 else .007)
    R=extra@adj
   if name=='thigh':R=rotation(d,[side*.001,-.043 if side==1 else -.021,-.382])@adj
   if name=='shin':R=rotation(d,[side*.006,.031,-.380])@adj
   if name=='foot':R=rotate([0,0,1],side*.07)
  tr[key]=(R,c-R@a);new[key]=[c.tolist(),(R@(b-a)+c).tolist(),parent,(R@z).tolist()]
 return tr,new
def load(n,tr):
 a=np.load('work/'+n+'.npz');p=a['p'].astype(float);b=a['b'];q=p.copy()
 # Use native weights for the arms and the hands. Keep the sari skirt in its standing pose.
 if n!='sari':
  for j,(key,(R,T))in enumerate(tr.items()):
   if key[1]!='-':continue
   sub=b[:,j]>1.e-6;pts=p[sub]
   q[sub]+=((pts@R.T+T)-pts)*b[sub,j,None]
 return q,a['t'],a['m'].flatten(),b
def crop(p,t,b):
 # Retain shoulder, thorax and the base of the neck. Continue its actual edge rings inside the jaw.
 keep=(p[:,2]<1.312+.304*(p[:,1]+.060))|(p[:,2]<1.28)
 t=t[keep[t].all(1)]
 ids,inv=np.unique(t.ravel(),return_inverse=True);p=p[ids];t=inv.reshape(-1,3);b=b[ids]
 edge=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);edges,idx,c=np.unique(np.sort(edge,axis=1),axis=0,return_index=True,return_counts=True)
 e=edge[idx[c==1]];e=e[(p[e,2].min(1)>1.268)]
 ring=np.unique(e);old=ring
 a=np.arctan2(p[ring,0],-.008-p[ring,1])
 for j in range(1,9):
  u=j/8.;pt=mix(p[ring],v(.048*sin(a),-.034-.047*cos(a),1.403-.006*cos(a)),u)
  new=len(p)+np.arange(len(pt));p=np.vstack([p,pt])
  w=b[ring]*(1-u);w[:,list(rig).index('head')]+=u;b=np.vstack([b,w])
  i,k=np.searchsorted(ring,e).T
  t=np.vstack([t,np.array([old[k],old[i],new[i]]).T,np.array([new[i],new[k],old[k]]).T]);old=new
 return p,t,b
def body(M):
 tr,R=pose();M.rig=R
 p,t,mi,b=load('body',tr);p,t,b=crop(p,t,b)
 x,y,z=p.T;d=sm(1.254,1.35,z)*sm(.108,.055,abs(x));c=grad(SKIN,'995036',.51*d)
 M.section('01 • Body and hands',None);M.add(p,t,c,1,b)
 p,t,mi,b=load('blouse',tr)
 # Taper the choli below the waist so the fabric stays inside the tucked sari.
 tuck=sm(.987,.93,p[:,2])
 p[:,0]*=1-.073*tuck
 p[:,1]-=.007*tuck*sm(.015,.07,p[:,1])
 # Distinct brocade and mustard piping at both fitted sleeves.
 center=np.array(R['l-upper_arm'][0]);dire=unit(np.array(R['l-upper_arm'][1])-center)
 g=p.copy();g[:,0]=abs(g[:,0]);along=(g-center)@dire
 seam=(g[:,0]>.144)&(along>.099)
 colors=np.broadcast_to(rgb('962a3c'),p.shape).copy()
 colors[seam&(along>.110)] =rgb('7b2530')
 colors[seam&(along>.12)]=rgb('e5a843')
 colors[seam&(along>.133)]=rgb('71232d')
 colors[seam&(along>.142)]=rgb('efb74e')
 colors[seam&(along>.148)]=rgb('7a2330')
 M.section('02 • Choli',None);M.add(p,t,colors,0,b)
 from cloth import weave
 weave(M,True);weave(M,False)
 for h in ('l-','r-'):
  M.section('04 • Bangles '+h[0],h+'forearm')
  a=np.array(R[h+'hand'][0]);b=np.array(R[h+'forearm'][0]);d=unit(b-a)
  for j in range(4):
   ring(M,a+d*(.009+j*.0063),d,.037+j*.00039,.0027 if j!=2 else .003,'eaa344' if j!=2 else 'a12e24',2 if j!=2 else 0)
if __name__=='__main__':
 M=Mesh();body(M);M.join()
 for a in [0,53,162]:view(M,a=a,z=.77,h=1.84,w=398,H=754,s=1).save(f'work/b{a}.jpg',quality=93)
