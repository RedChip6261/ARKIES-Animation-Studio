"""Reversible candidate generation for E002 surgical geometry probes only.
Does not certify approval. Run on a disposable checkout; exact source diff emitted."""
import argparse,pathlib,difflib,json
p=argparse.ArgumentParser();p.add_argument('--x',type=float,default=48);p.add_argument('--z',type=float,default=85);p.add_argument('--yaw',type=float,default=-65);p.add_argument('--lean',type=float,default=13);p.add_argument('--withdraw-y',type=float,default=-34);p.add_argument('--mode',choices=['hair','pour','A'],required=True);p.add_argument('--out',required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[2];out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
def rep(s,old,new):
    if s.count(old)!=1:raise ValueError('anchor count '+str(s.count(old))+': '+old)
    return s.replace(old,new)
def change(file,fn):
    f=root/file;s=f.read_text();n=fn(s);f.write_text(n);(out/(f.name+'.patch')).write_text(''.join(difflib.unified_diff(s.splitlines(True),n.splitlines(True),fromfile='a/'+file,tofile='b/'+file)))
if a.mode=='hair':
    def hair(s):
        s=rep(s,'[134,[12,96]],[137.2,[12,96]],[139.2,[42,40]]',f'[134,[{a.x:g},{a.z:g}]],[136.4,[{a.x:g},{a.z:g}]],[137.3,[65,114]],[139.2,[42,40]]')
        s=rep(s,"const toward=window(t,128,132,137.7,140.0);","const toward=window(t,128,132,137.7,140.0);")
        s=rep(s,"mix(40,-83,toward),'idle',t<134?'disappointed':t<138?'smile':'worry',frame48);L.lean=8;",f"mix(40,{a.yaw:g},toward),'idle',t<134?'disappointed':t<138?'smile':'worry',frame48);L.lean=8+{a.lean-8:g}*toward;")
        s=rep(s,'[[128,134],[137.2,139.2],[145,150]],lpKeys,at=>mix(40,-83,window(at,128,132,137.7,140.0))',f'[[128,134],[136.4,139.2],[145,150]],lpKeys,at=>mix(40,{a.yaw:g},window(at,128,132,137.7,140.0))')
        s=rep(s,"contact(L,'Far',h.toArray(),[-.64,-.76,-.1],[-.84,.42,-.10],window(t,133.0,134.65,136.5,137.65),support,\"touch\",\"hair\");",f"const withdrawal=G(t,136.5,137.18);h.add(V(62*withdrawal,{a.withdraw_y:g}*withdrawal,25*withdrawal));\n   contact(L,'Far',h.toArray(),[-.64,-.76,-.1],[-.84,.42,-.10],window(t,133.0,134.65,137.05,137.8),support,\"touch\",\"hair\");")
        return s
    change('src/episode2.js',hair)
    def partial(s):
        anchor='const pole=V(s*.43,-.82,1);if(hit.elbowPole)pole.lerp(V(...hit.elbowPole),sm(0,1,amount));'
        return rep(s,anchor,anchor+"\n      if(o.e2Hands&&hit.prop==='hair'){const wristQ=a.handQ.clone().slerp(q,amount),dir=V(0,-1,0).applyQuaternion(wristQ);const optimal=wanted.clone().addScaledVector(dir,-88).sub(a.S).normalize();pole.lerp(optimal,sm(.04,.22,amount)*(1-sm(.80,.98,amount)));}")
    change('src/performance.js',partial)
if a.mode=='pour':
    def pour(s):
        anchor="contact(L,'Near',handlePoint,[-1,0,0],[0,-1,.05],window(t,15.8,17.1,19.15,20),[.72,.72,.75,.78,.70],\"pitcher\",\"pitcher\");"
        return rep(s,anchor,anchor+'\n   if(L.contact.Near)L.contact.Near.elbowPole=[0,1,.5];')
    change('src/episode2.js',pour)
if a.mode=='A':
    change('src/performance.js',lambda s:rep(s,'Math.max(101,Math.abs(old.x-k.root.x))','Math.max(111,Math.abs(old.x-k.root.x))'))
(out/'candidate.json').write_text(json.dumps(vars(a),indent=2)+'\n')
