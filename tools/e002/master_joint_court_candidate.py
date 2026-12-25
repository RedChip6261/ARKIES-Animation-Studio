"""Generate a disposable combined courtyard staging candidate from source-ranked poses."""
import argparse,pathlib,difflib,json
p=argparse.ArgumentParser();p.add_argument('--kdx',type=int,required=True);p.add_argument('--near',type=int,default=10);p.add_argument('--far',type=int,default=-50);p.add_argument('--out',required=True);a=p.parse_args();root=pathlib.Path(__file__).resolve().parents[2];out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
def change(file,fn):
 f=root/file;s=f.read_text();n=fn(s);f.write_text(n);(out/(f.name+'.patch')).write_text(''.join(difflib.unified_diff(s.splitlines(True),n.splitlines(True),fromfile='a/'+file,tofile='b/'+file)))
def rep(s,old,new,n=1):
 if s.count(old)!=n:raise ValueError('anchor '+old+' count '+str(s.count(old)))
 return s.replace(old,new)
def source(s):
 i=s.index('if(t<50){');j=s.index('}else if(t<100)',i);q=s[i:j];seat=-75+a.kdx
 q=rep(q,'[1.45,[-75,105]],[2.65,[-75,0]],\n     [46.5,[-75,0]],[48.05,[-75,105]]',f'[1.45,[{seat},105]],[2.65,[{seat},0]],\n     [46.5,[{seat},0]],[48.05,[{seat},105]]')
 q=rep(q,'V(-75,0,0),rot(0,20,0)',f'V({seat},0,0),rot(0,20,0)',2)
 q=rep(q,'side=>V(side*39,21.99,124).applyMatrix4(seatM)',f'side=>V(side>0?{a.near}:{a.far},21.99,124).applyMatrix4(seatM)')
 q=rep(q,"[['Near',39],['Far',-39]]",f"[['Near',{a.near}],['Far',{a.far}]]")
 q=rep(q,'[21.5,[45,65]],[42,[45,65]]','[21.5,[55,65]],[42,[55,65]]')
 q=rep(q,'const weight=window(t,23.9,26.6,39.1,42.3);','const weight=window(t,23.9,26.6,35.9,37.15);')
 q=rep(q,'[0,[45,233,140]],[44,[45,233,140]]','[0,[45,233,200]],[44,[45,233,200]]')
 q=rep(q,'[79,263,145]','[79,263,205]',4);q=rep(q,'[79,320,145]','[79,320,205]',2)
 return s[:i]+q+s[j:]
def set_layout(s):
 s=rep(s,"box('Buttermilk work stool',(.173,-.43,.61)","box('Buttermilk work stool',(.173,-.61,.61)")
 return rep(s,'for y in [-.55,-.31]:box(\'Stool leg\'','for y in [-.73,-.49]:box(\'Stool leg\'')
change('src/episode2.js',source);change('tools/e002/render_set.py',set_layout)
(out/'candidate.json').write_text(json.dumps(vars(a),indent=2)+'\n')
