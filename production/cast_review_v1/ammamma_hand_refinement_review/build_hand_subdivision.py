"""Connected, conforming local Loop refinement of actual body hand triangles.
All old indices are retained. Contact anchors and adjoining transition loops are unmodified.
Sparse matrix maps exact preexisting rig evaluated source to refined positions.
"""
from pathlib import Path
import os
import numpy as np,json
from scipy.sparse import csr_matrix,save_npz
P=Path(os.environ["ARKIES_AMMAMMA_STUDIO"]).resolve();D=np.load(P/'work/actor.npz');meta=json.load(open(P/'work/parts.json'));a,n,off,nt=meta['sections'][0][1:5];old=D['tri'][off:off+nt,:3];p=D['xyz'][:n];w=D['weights0'];names=list(meta['rig']);mask=np.zeros(n,bool)
for side in 'lr':
 ids=[i for i,k in enumerate(names)if k.startswith((side+'-hand',side+'-finger'))and i<w.shape[1]]
 mask|=w[:,ids].sum(1)>.20
sel=mask[old].all(1);anchors=set(json.load(open('hand_contact_anchors.json'))); repair=set(json.load(open('thumb_repair_anchors.json'))); contact_count=len(anchors); anchors|=repair
# Edge adjacency and selected-triangle incidence.
edges={};vertfaces=[[]for _ in range(n)];nbr=[set()for _ in range(n)]
for i,(a,b,c) in enumerate(old):
 for x,y,opp in [(a,b,c),(b,c,a),(c,a,b)]:
  key=(min(x,y),max(x,y));edges.setdefault(key,[]).append((i,opp));nbr[x].add(y);nbr[y].add(x)
 for x in (a,b,c):vertfaces[x].append(i)
split={k:n+j for j,k in enumerate(sorted(k for k,v in edges.items()if any(sel[i]for i,o in v)))}
# One-ring around protected contact anchors is also retained. This avoids near-contact
# silhouette shrink and prevents smoothing a neighboring endpoint behind a grip surface.
protected=anchors|{y for x in anchors for y in nbr[x]}
rr=[];cc=[];vv=[]
def setrow(i,weights):
 for j,k in weights.items():rr.append(i);cc.append(j);vv.append(k)
for i in range(n):
 if mask[i]and i not in protected and len(nbr[i])>=3 and vertfaces[i] and all(sel[k]for k in vertfaces[i]):
  degree=len(nbr[i]);beta=(3/16 if degree==3 else 3/(8*degree))*.74
  setrow(i,{i:1-beta*degree,**{j:beta for j in nbr[i]}})
 else:setrow(i,{i:1.})
for k,i in split.items():
 x,y=k;adj=edges[k]
 if len(adj)==2 and all(sel[j]for j,o in adj)and not(protected&{x,y,*[o for j,o in adj]}):
  # Smooth through both incident triangles; controlled .74 blend.
  b=.125*.74;weights={x:.5-b,y:.5-b}
  for _,o in adj:weights[o]=weights.get(o,0)+b
  setrow(i,weights)
 else:setrow(i,{x:.5,y:.5})
M=csr_matrix((vv,(rr,cc)),shape=(n+len(split),n),dtype=np.float32)
assert np.max(np.abs(np.asarray(M.sum(1)).ravel()-1))<1.e-6
F=[]
for i,(a,b,c) in enumerate(old):
 e=[split.get(tuple(sorted((a,b)))),split.get(tuple(sorted((b,c)))),split.get(tuple(sorted((c,a))))]
 count=sum(x is not None for x in e)
 if count==0:F.append((a,b,c))
 elif count==3:
  x,y,z=e;F.extend([(a,x,z),(x,b,y),(z,y,c),(x,y,z)])
 elif count==1:
  s=e.index(next(x for x in e if x is not None));vs=np.roll([a,b,c],-s);x=e[s];v0,v1,v2=vs;F.extend([(v0,x,v2),(x,v1,v2)])
 else:
  s=(e.index(None)+1)%3;vs=np.roll([a,b,c],-s);v0,v1,v2=vs;x,y=np.roll(e,-s)[:2];F.extend([(v1,y,x),(v0,x,v2),(x,y,v2)])
F=np.array(F,'i')
# Verify all edges share exactly matching segmented topology, no dangling internal seams.
def counts(t):
 e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);u,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True);return {'boundary':int((c==1).sum()),'nonmanifold':int((c>2).sum())}
Pnew=M@p
delta=np.linalg.norm(Pnew[:n]-p,axis=1)
# Restore contact anchors bit-exact after sparse arithmetic; identity row ensures this anyway.
assert np.array_equal(Pnew[list(protected)],p[list(protected)])
save_npz('hand_refinement_map.npz',M)
new_w=M@w;new_w/=new_w.sum(1)[:,None].clip(1.e-12)
np.savez_compressed('hand_refinement_native.npz',vertices=Pnew,tri=F,weights=new_w,colors=M@D['tint'][:n],mask=np.r_[mask,np.ones(len(split),bool)],anchors=np.array(sorted(protected)))
report={'source_verts':n,'source_faces':len(old),'new_verts':len(Pnew),'new_faces':len(F),'hand_selected_faces':int(sel.sum()),'protected_vertices':len(protected),'actual_contact_anchors':contact_count,'thumb_geometry_anchors':len(repair),'max_old_vertex_shift_mm':float(delta.max()*1000),'changed_old_vertices':int((delta>1.e-8).sum()),'topology_before':counts(old),'topology_after':counts(F),'method':'connected conforming selective triangle subdivision and anchor-constrained local Loop smoothing; persistent barycentric sparse map, no image processing'}
Path('hand_refinement_report.json').write_text(json.dumps(report,indent=2));print(report)
