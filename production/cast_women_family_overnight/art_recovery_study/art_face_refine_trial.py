"""Bounded native style warp and surface colour art study (no main asset changes)."""
import json,numpy as np,pathlib,hashlib,sys
R=pathlib.Path(__file__).resolve().parents[1];role=sys.argv[1];version=sys.argv[2]if len(sys.argv)>2 else '';src=R/'output'/(role+'_art_drape_trial_'+('v3' if version=='_v3' else 'v2'));o=R/'output'/(role+'_art_style_trial'+version);o.mkdir(exist_ok=True)
g=np.load(src/'geometry.npz');P=g['p'].copy();C=g['c'].copy();T=g['tri'];rec=json.load(open(src/'native.json'));Q=P.copy()
def ga(x,c,w):return np.exp(-((x-c)/w)**2)
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
for k,a,n,*_ in rec['sections']:
 if not ('integrated CC0' in k or k.startswith('Face') or k.startswith('Hair')):continue
 q=Q[a:a+n];p=P[a:a+n];col=C[a:a+n];x,y,z=p.T
 if role=='tata':
  # Reduce lower face fullness, tighten jaw in profile and smooth jaw-neck
  # transition continuously. Preserve eye position, age lines, ear anatomy.
  j=ga(z,1.422,.034)*sm((z-1.365)/.038);cheek=ga(z,1.464,.027)
  q[:,0]=x*(1-.22*j-.055*cheek)
  q[:,1]=y+.010*j*sm((-.09-y)/.10)-.007*j*sm((y+.08)/.085)
  q[:,2]=z+.003*j*sm((-.07-y)/.13)-.009*sm((z-1.536)/.074)
  if 'integrated CC0' in k:
   # Soft grey root field under real rough stubble, not a glued beard mass.
   angle=np.arctan2(abs(x),-.096-y)
   beard=sm((z-1.384)/.022)*(1-sm((z-(1.441+.009*sm(angle/.9)))/.017))*(1-sm((angle-1.12)/.28))
   base=np.array([.43,.38,.34]);col[:]=col*(1-.32*beard[:,None])+base*(.32*beard[:,None])
   hair=sm((z-1.466)/.015)*(1-sm((z-1.541)/.022))*sm((angle-.78)/.50)
   col[:]=col*(1-.68*hair[:,None])+np.array([.43,.43,.43])*(.68*hair[:,None])
  elif 'stubble' in k:col[:]=col*.85+np.array([.44,.43,.41])*.15
  elif 'scalp' in k:col[:]=col*.84+np.array([.45,.45,.44])*.16
 else:
  # Young seer lower jaw and mouth soften, face identity remains distinct,
  # natural taper to upper neck and no generic stretched V-chin.
  j=ga(z,1.49,.035)*sm((z-1.44)/.025)
  q[:,0]=x*(1+.10*j);q[:,2]=z+.0025*j
  if 'eye, lids, brow' in k:
   # Keep the eye untouched; taper actual existing brow as a less uniform arc.
   b=q[-756:].reshape(9,84,3);mid=b[4,:,2].copy();s=np.sin(np.pi*np.linspace(0,1,84));b[:,:,2]=mid[None,:]+(b[:,:,2]-mid[None,:])*.70
  elif 'scalp' in k:
   # Fine tonal variation follows existing sculpted hair bands.
   flow=.5+.5*np.sin(190*z+55*x);col[:]=col*(.94+.12*flow[:,None])
rec['geometrySHA']=hashlib.sha256(Q.tobytes()+T.tobytes()).hexdigest();rec['role']=role+'_art_style_trial'+version;np.savez_compressed(o/'geometry.npz',p=Q,tri=T,c=C);json.dump(rec,open(o/'native.json','w'),indent=1)
json.dump({'role':role,'source_sha':hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest(),'selected_sha':rec['geometrySHA'],'geometry_changed_vertices':int(np.count_nonzero(np.linalg.norm(Q-P,axis=1)>1e-8)),'max_position_change_m':float(np.max(np.linalg.norm(Q-P,axis=1))),'kept_topology':True,'scope':'bounded art-only native coordinate warp and hair-root tint'},open(o/'art_face_QA.json','w'),indent=2)
