"""Scoped deterministic base-geometry support evidence for bridge, temple columns and cold ancient wick.
No claim of collision-free animation or general scene approval."""
from pathlib import Path
import json,math
B=Path(__file__).resolve().parents[2]/'occurrence_priority';R=B/'renders'
def components(g):
 v=g['vertices_mm'];points=[tuple(v[i:i+3])for i in range(0,len(v),3)];parent=list(range(len(points)))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def union(a,b):a=root(a);b=root(b);parent[a]=b
 ix=g['indices']
 for i in range(0,len(ix),3):a,b,c=ix[i:i+3];union(a,b);union(a,c)
 C={}
 for i,p in enumerate(points):C.setdefault(root(i),[]).append(p)
 return [[(min(x[i] for x in c),max(x[i] for x in c)) for i in range(3)] for c in C.values()]
rows=[]
for k in ['E007_S1','E007_S2','E007_S3']:
 mesh=json.load(open(R/k/'ThreeMesh.json'));groups=[g for g in mesh['meshes'] if g['group'].startswith('P02 Causeway')];c=[(g['material'],b) for g in groups for b in components(g)]
 spanning=[b for m,b in c if b[1][1]-b[1][0]>7000]
 assert len(spanning)==1,(k,len(spanning));board=spanning[0];width=board[0][1]-board[0][0];length=board[1][1]-board[1][0];assert width<=600 and length>=7300
 supports=[]
 for m,b in c:
  if m!='wood':continue
  ox=max(0,min(board[0][1],b[0][1])-max(board[0][0],b[0][0]));oy=max(0,min(board[1][1],b[1][1])-max(board[1][0],b[1][0]))
  if ox>200 and oy>100 and b[2][1]>=board[2][0] and b[2][1]<=board[2][0]+20:supports.append(b)
 assert len(supports)>=2,(k,supports)
 rows.append({'occurrence':k,'check':'One continuous spanning timber board, actual supported two bank ends','board_width_mm':width,'board_length_mm':length,'board_bottom_mm':board[2][0],'support_count':len(supports),'support_vertical_overlap_mm':[b[2][1]-board[2][0] for b in supports],'pass':True})
for e in range(9,13):
 for n in range(1,4):
  k=f'E{e:03d}_S{n}';q=json.load(open(R/k/'QA.json'));m=json.load(open(R/k/'ThreeMesh.json'))
  if q['layout_family'] not in ('temple','temple_steps','temple_passage'):continue
  checks=[]
  for f in q['exact_layout_features']:
   l=f['label'].lower()
   if not ('pillar' in l or 'door frame' in l or 'arch opening' in l or 'recess' in l):continue
   prefix=f['id']+' ';groups=[g for g in m['meshes'] if g['group'].startswith(prefix)]
   if not groups:continue
   c=[b for g in groups for b in components(g)]
   intervals=sorted((b[2][0],b[2][1]) for b in c)
   mx=intervals[0][1];gaps=[]
   for low,high in intervals[1:]:
    if low>mx:gaps.append(low-mx)
    mx=max(mx,high)
   # True support component ranges are continuous along Z; exact 1mm coordinate quantization tolerance.
   checks.append({'feature':f['id']+' '+f['label'],'vertical_span_mm':[intervals[0][0],mx],'positive_vertical_gaps_mm':gaps,'pass':max(gaps,default=0)<=1})
  assert all(x['pass'] for x in checks),(k,checks)
  cold=None
  if q['layout_family']=='temple':
   g=[g for g in m['meshes'] if g['group'].startswith('P04 Altar object')];cold={'ancient_altar_materials':sorted(set(x['material'] for x in g)),'has_torch_mesh':any(x['material']=='torch' for x in g),'pass':bool(g) and not any(x['material']=='torch' for x in g)};assert cold['pass']
  rows.append({'occurrence':k,'check':'Vertical support continuity of authored pillar / doorway / recess components; cold ancient altar wick not pre-lit','column_checks':checks,'cold_ancient_wick':cold,'pass':True})
(B/'qa/arc_support_qa.json').write_text(json.dumps(rows,indent=2));print('bridge',sum('board_width_mm' in r for r in rows),'column_scene_rows',sum('column_checks' in r for r in rows),'column_feature_checks',sum(len(r.get('column_checks',[])) for r in rows),'cold_wick_checks',sum(bool(r.get('cold_ancient_wick')) for r in rows),'all_pass',all(x['pass'] for x in rows))
