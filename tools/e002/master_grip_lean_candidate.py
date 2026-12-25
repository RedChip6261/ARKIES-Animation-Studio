"""Disposable exact wrist support / pinch / return candidate, no approval."""
import argparse,pathlib,difflib,json
p=argparse.ArgumentParser();p.add_argument('--variant',choices=['lean14'],required=True);p.add_argument('--out',required=True);a=p.parse_args();root=pathlib.Path(__file__).resolve().parents[2];f=root/'src/episode2.js';s=f.read_text();n=s;out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
def rep(old,new):
 global n
 if n.count(old)!=1:raise ValueError('anchor '+old)
 n=n.replace(old,new)
depth,advance,offset=(-24,8,6)
rep("L=person('lakshmi',lp,-62,'idle',t<36?'worry':'resolve',frame48);L.lean=7;","L=person('lakshmi',lp,-62,'idle',t<36?'worry':'resolve',frame48);L.lean=7+7*window(t,23.4,26.4,35.9,37.15);")
rep('const p=INTERACTIONS.pinch, i=','const p=a.id===\'lakshmi\'?INTERACTIONS.elderPinch:INTERACTIONS.pinch, i=')
rep("contact(K,'Far',[-35,279+3*turn,111+3*turn]", "const inspect=G(t,37.15,37.8);\n   contact(K,'Far',[-35-45*inspect,279+3*turn-10*inspect,111+3*turn-15*inspect]")
rep('const towardElbow=elbow.sub(wrist).normalize();','const towardElbow=elbow.sub(wrist).normalize();\n   const radial=anchor.clone().sub(wrist);radial.addScaledVector(towardElbow,-radial.dot(towardElbow)).normalize();')
rep('anchor.clone().addScaledVector(towardElbow,17).add(V(1,-15,-12)).toArray()',f'wrist.clone().addScaledVector(towardElbow,{advance}).add(V(1,{depth},-4)).toArray()')
rep('[-.8,0,.6],weight,support,"support","thread");','[-.8,0,.6],weight,support,"support","thread");\n   if(L.contact.Far?.prop==="thread")L.contact.Far.elbowPole=[-.1,-.6,-.65];')
rep('[.98,.16,-.1],[-.20,-.65,.73],window(t,26.5,28.9,35.05,36.12)','[.7,-.5,-.5],[-.65,-.55,.5],window(t,26.5,28.9,35.05,36.12)')
rep('anchor.clone().add(V(2+4*draw+3*turn,2+2*draw+2*turn,-1)).toArray()',f'anchor.clone().add(V(2+4*draw+3*turn,2+2*draw+2*turn,-1)).addScaledVector(radial,{offset}).toArray()')
rep('addScaledVector(radial,6).toArray());','addScaledVector(radial,6).toArray());\n   if(L.contact.Near?.prop==="thread")L.contact.Near.elbowPole=[0,-.2,1];')
rep('anchor.clone().add(V(3,4,2)).toArray()','anchor.clone().add(V(3,4,2)).addScaledVector(radial,3).toArray()')
fingers='V(0,-1,.05)'
pole='[.2,.05,.7]'
rep("handCup(L,'Near',cup,1,G(t,44.2,46.1));",f"handCup(L,'Near',cup,1,G(t,44.2,46.1));\n   if(L.contact.Near?.prop==='cup'){{L.contact.Near.fingers={fingers}.transformDirection(matrix(L).invert()).toArray();L.contact.Near.elbowPole={pole};}}")
f.write_text(n);(out/'episode2.js.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),n.splitlines(True),fromfile='a/src/episode2.js',tofile='b/src/episode2.js')));(out/'candidate.json').write_text(json.dumps(vars(a),indent=2)+'\n')
