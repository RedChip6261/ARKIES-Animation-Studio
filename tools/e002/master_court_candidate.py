"""Generate disposable E002 post-knot warning placement candidate, exact source patch."""
import argparse,pathlib,difflib,json
p=argparse.ArgumentParser();p.add_argument('--variant',required=True,choices=['warning80','warning95']);p.add_argument('--out',required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[2];f=root/'src/episode2.js';s=f.read_text();n=s
def rep(old,new):
 global n
 if n.count(old)!=1:raise ValueError('anchor '+old)
 n=n.replace(old,new)
if a.variant=='warning80':p0,p1,x,z,yaw=34.8,36.25,80,55,-18
else:p0,p1,x,z,yaw=35.05,37.25,95,62,-24
rep('[21.5,[45,65]],[42,[45,65]]',f'[21.5,[45,65]],[{p0},[45,65]],[{p1},[{x},{z}]],[42,[{x},{z}]]')
rep("L=person('lakshmi',lp,-62,'idle',t<36?'worry':'resolve',frame48);L.lean=7;",f"L=person('lakshmi',lp,mix(-62,{yaw},window(t,{p0},{p1},42,44)),'idle',t<36?'worry':'resolve',frame48);L.lean=7;")
rep('walkWindow(L,t,[[15.2,17.15],[19.2,21.5],[42,46],[46,50]],lpKeys);',f'walkWindow(L,t,[[15.2,17.15],[19.2,21.5],[{p0},{p1}],[42,46],[46,50]],lpKeys,at=>mix(-62,{yaw},window(at,{p0},{p1},42,44)));')
rep('const weight=window(t,23.9,26.6,39.1,42.3);','const weight=window(t,23.9,26.6,35.8,37.15);')
f.write_text(n);out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True);(out/'episode2.js.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),n.splitlines(True),fromfile='a/src/episode2.js',tofile='b/src/episode2.js')));(out/'candidate.json').write_text(json.dumps(vars(a)))
