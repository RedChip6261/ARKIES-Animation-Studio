"""Disposable exact wrist support / pinch / return candidate, no approval."""
import argparse,pathlib,difflib,json
p=argparse.ArgumentParser();p.add_argument('--variant',choices=['gripA','gripB'],required=True);p.add_argument('--out',required=True);a=p.parse_args();root=pathlib.Path(__file__).resolve().parents[2];f=root/'src/episode2.js';s=f.read_text();n=s;out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
def rep(old,new):
 global n
 if n.count(old)!=1:raise ValueError('anchor '+old)
 n=n.replace(old,new)
depth,advance,offset=(-24,22,4) if a.variant=='gripA' else (-28,26,6)
rep('const p=INTERACTIONS.pinch, i=','const p=a.id===\'lakshmi\'?INTERACTIONS.elderPinch:INTERACTIONS.pinch, i=')
rep("contact(K,'Far',[-35,279+3*turn,111+3*turn]", "const inspect=G(t,37.15,37.8);\n   contact(K,'Far',[-35-45*inspect,279+3*turn-10*inspect,111+3*turn-15*inspect]")
rep('const towardElbow=elbow.sub(wrist).normalize();','const towardElbow=elbow.sub(wrist).normalize();\n   const radial=anchor.clone().sub(wrist);radial.addScaledVector(towardElbow,-radial.dot(towardElbow)).normalize();')
rep('anchor.clone().addScaledVector(towardElbow,17).add(V(1,-15,-12)).toArray()',f'wrist.clone().addScaledVector(towardElbow,{advance}).add(V(1,{depth},-4)).toArray()')
rep('anchor.clone().add(V(2+4*draw+3*turn,2+2*draw+2*turn,-1)).toArray()',f'anchor.clone().add(V(2+4*draw+3*turn,2+2*draw+2*turn,-1)).addScaledVector(radial,{offset}).toArray()')
rep('anchor.clone().add(V(3,4,2)).toArray()','anchor.clone().add(V(3,4,2)).addScaledVector(radial,3).toArray()')
fingers='V(0,-.65,.76)' if a.variant=='gripA' else 'V(0,-.82,.57)'
pole='[.4,-.35,.65]' if a.variant=='gripA' else '[.3,-.6,.7]'
rep("handCup(L,'Near',cup,1,G(t,44.2,46.1));",f"handCup(L,'Near',cup,1,G(t,44.2,46.1));\n   if(L.contact.Near?.prop==='cup'){{L.contact.Near.fingers={fingers}.transformDirection(matrix(L).invert()).toArray();L.contact.Near.elbowPole={pole};}}")
f.write_text(n);(out/'episode2.js.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),n.splitlines(True),fromfile='a/src/episode2.js',tofile='b/src/episode2.js')));(out/'candidate.json').write_text(json.dumps(vars(a),indent=2)+'\n')
