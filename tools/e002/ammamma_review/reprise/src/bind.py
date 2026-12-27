import numpy as np,json
from scipy.spatial import cKDTree
from pathlib import Path
rig=json.load(open('assets/rig.json'));names=list(rig)
a=np.load('assets/actor.npz');b=np.load('assets/body.npz')
v=a['xyz'];w=b['b'];p=b['p'];q=b['t'];arrays={}
import os,sys
sys.path.insert(0,str(Path('../final/src').resolve()))
os.chdir('../final')
import body
tr,R=body.pose();p=body.load('body',tr)[0]
os.chdir('../reprise')
keep=(p[:,2]<1.312+.304*(p[:,1]+.060))|(p[:,2]<1.28)
q=q[keep[q].all(1)]
index,inv=np.unique(q.ravel(),return_inverse=True)
assert np.array_equal(inv.reshape(-1,3),a['tri'][:len(q),:3])
arrays['skin']=index
p=b['p']
first=len(index);size=(9615-first)//8;assert size*8+first==9615
ring=cKDTree(v[:first]).query((v[first:first+size]*8-v[9615-size:9615])/7)[1];arrays['neck']=ring
assert len(set(ring))==size
arrays['skull']=np.flatnonzero((p[:,2]>1.455)&(w[:,names.index('head')]>.92))[::3]
arrays['chest']=np.flatnonzero((p[:,2]>1.00)&(p[:,2]<1.232)&(abs(p[:,0])<.097))[::2]
for side in ['l','r']:
 mask=(w[:,names.index(side+'-forearm')]>.88)
 arrays[side]=np.flatnonzero(mask)
print('anchors',[(n,len(k)) for n,k in arrays.items()])
ctrl=np.load('assets/ribbon.npy')
for name,st,en,a0,a1 in [('fall',22199,56524,157*41,len(ctrl)),('skirt',56524,90604,0,157*41)]:
 x=v[st:en];d,j=cKDTree(ctrl[a0:a1]).query(x,6)
 wt=(d+.005)**(-2.2);wt/=wt.sum(1)[:,None]
 arrays[name+'_ids']=(j+a0).astype('i4')
 arrays[name+'_wt']=wt.astype('f')
 arrays[name+'_src']=ctrl[a0:a1]
np.savez('assets/bind.npz',**arrays)
