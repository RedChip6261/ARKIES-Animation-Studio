"""Reversible candidate generation for E002 surgical geometry probes only.
Does not certify approval. Run on a disposable checkout; exact source diff emitted."""
import argparse,pathlib,difflib,json
p=argparse.ArgumentParser();p.add_argument('--x',type=float,default=48);p.add_argument('--z',type=float,default=85);p.add_argument('--yaw',type=float,default=-65);p.add_argument('--lean',type=float,default=13);p.add_argument('--withdraw-y',type=float,default=-34);p.add_argument('--variant',default='balanced');p.add_argument('--mode',choices=['hair','pour'],required=True);p.add_argument('--out',required=True);a=p.parse_args()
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
        s=rep(s,'V(36,54,8).applyQuaternion(ref.headQ)','V(52,42,-8).applyQuaternion(ref.headQ)')
        s=rep(s,'[-.64,-.76,-.1],[-.84,.42,-.10]','[-.8,-.45,.3],[-.47,.84,0]')
        if a.variant in ('arc1','arc2','arc3','arc4','arc5','arc6','cup-in','cup-in-soft'):
            target='[-75,305,130]' if a.variant in ('arc1','arc2','arc3','arc4','arc5','arc6','cup-in') else '[-65,312,140]'
            s=rep(s,'cup=interp([-43,319,151],lip.add(V(10,-26,16)).toArray(),sip);',
                  f"const reassuranceHold=window(t,132.3,133.65,137.6,139.0);\n   const heldCup=interp([-43,319,151],{target},reassuranceHold);\n   cup=interp(heldCup,lip.add(V(10,-26,16)).toArray(),sip);")
        if a.variant in ('arc1','arc2','arc3','arc4','arc5','arc6'):
            endpoint={'arc5':'[62,110]','arc6':'[60,108]'}.get(a.variant,'[64,112]')
            s=rep(s,'[137.3,[65,114]]',f'[137.3,{endpoint}]')
            if a.variant in ('arc3','arc4'):s=rep(s,'[[128,134],[136.4,139.2],[145,150]]','[[128,134],[136.4,137.3],[137.3,139.2],[145,150]]')
            arc={'arc1':'48,20,40','arc2':'62,32,50','arc3':'92,18,55','arc4':'85,25,64','arc5':'100,22,64','arc6':'104,28,68'}[a.variant]
            dx,dy,dz=arc.split(',')
            s=rep(s,'const withdrawal=G(t,136.5,137.18);',f'const riseArc=window(t,133.0,133.65,134.18,134.65);h.add(V({dx}*riseArc,{dy}*riseArc,{dz}*riseArc));\n   const withdrawal=G(t,136.5,137.18);')
        if a.variant=='cup-in-soft':
            s=rep(s,'L.contact.Far.elbowPole=[.88,-.45,-.75]','L.contact.Far.elbowPole=[.75,.4,-1]')
        return s
    change('src/episode2.js',hair)
    def partial(s):
        anchor='const pole=V(s*.43,-.82,1);if(hit.elbowPole)pole.lerp(V(...hit.elbowPole),sm(0,1,amount));'
        return rep(s,anchor,anchor+"\n      if(o.e2Hands&&hit.prop==='hair'){const wristQ=a.handQ.clone().slerp(q,amount),dir=V(0,-1,0).applyQuaternion(wristQ);const optimal=wanted.clone().addScaledVector(dir,-88).sub(a.S).normalize();pole.lerp(optimal,sm(.04,.22,amount)*(1-sm(.80,.98,amount)));}")
    change('src/performance.js',partial)
if a.mode=='pour':
    def pour(s):
        anchor="contact(L,'Near',handlePoint,[-1,0,0],[0,-1,.05],window(t,15.8,17.1,19.15,20),[.72,.72,.75,.78,.70],\"pitcher\",\"pitcher\");"
        if a.variant.startswith('pour'):
            shift=int(a.variant[4:])
            s=rep(s,'const handlePoint=[pitcher[0]+hx+4,pitcher[1]-137/3+hy,pitcher[2]+3];',f'const gripClearance={shift};const handlePoint=[pitcher[0]+hx+4+gripClearance*Math.cos(rotPitch),pitcher[1]-137/3+hy-gripClearance*Math.sin(rotPitch),pitcher[2]+3];')
        balanced=anchor.replace('[-1,0,0],[0,-1,.05]','[-.82,.35,-.45],[-.35,-.94,.05]')
        pole='[.2,-.3,.5]' if a.variant=='lower' else '[.43,-.4,1]'
        return rep(s,anchor,balanced+f'\n   if(L.contact.Near)L.contact.Near.elbowPole={pole};')
    change('src/episode2.js',pour)
(out/'candidate.json').write_text(json.dumps(vars(a),indent=2)+'\n')
