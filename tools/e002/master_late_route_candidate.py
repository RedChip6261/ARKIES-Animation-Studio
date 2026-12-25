import argparse,pathlib,difflib,json
p=argparse.ArgumentParser();p.add_argument('--x',type=int,required=True);p.add_argument('--z',type=int,required=True);p.add_argument('--out',required=True);a=p.parse_args();root=pathlib.Path(__file__).resolve().parents[2];f=root/'src/episode2.js';s=f.read_text();n=s
old='[139.2,[42,40]],[145,[42,40]]';assert n.count(old)==1;n=n.replace(old,f'[139.2,[{a.x},{a.z}]],[145,[{a.x},{a.z}]]')
old='   L.bodyDrop=7*window(t,137.35,137.55,137.8,138.15);\n';assert n.count(old)==1;n=n.replace(old,'')
f.write_text(n);out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True);(out/'episode2.js.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),n.splitlines(True),fromfile='a/src/episode2.js',tofile='b/src/episode2.js')));(out/'candidate.json').write_text(json.dumps(vars(a)))
