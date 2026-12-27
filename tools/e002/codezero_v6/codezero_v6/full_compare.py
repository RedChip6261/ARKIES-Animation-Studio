"""One paired end-to-end replay per revision on isolated copies of all 480 stills."""
from pathlib import Path
import shutil,os,hashlib,tempfile,subprocess as sp,sys,json
from engine import filehash
from compare import instrument,update
out='build/E002_V6_Review.mp4'
cmd=[sys.executable,'codezero_v6/arkies.py','delivery_spec.json','--workers','1','--target','delivery']
def baseline():
    tasks=json.loads(Path('delivery_spec.json').read_text())['shots']
    skipped=0
    for t in tasks:
        if t.get('frames'):
            argv=t['argv'];args=argv[:argv.index('-P')]+['-P','codezero_v6/guard.py','--',t['id']]
            r=sp.run(args,stdout=sp.PIPE,check=True)
            if b'Saved:' in r.stdout:raise RuntimeError('guard missed a frame')
            skipped+=1
        else:
            path=t['outputs'][0];Path(path).unlink(missing_ok=True)
            sp.run(t['argv'][:-1]+[path],check=True)
            if 'verify' in t:sp.run(t['verify'][:-1]+[path],check=True)
    print(json.dumps(dict(executed=len(tasks)-skipped,hits=skipped,rendered=0)))
def check(p):
    a=Path(p,out)
    return {q:filehash(p/q) for q in [out,'build/dialogue.wav','build/review.te.srt']}
def main(archive,sha):
    archive=Path(archive).resolve()
    assert filehash(archive)==sha
    with tempfile.TemporaryDirectory(dir='build') as space:
        roots={k:Path(space)/k for k in ('original','v6')}
        for k,p in roots.items():
            for f in ['cfg','codezero_v6','source']:shutil.copytree(f,p/f)
            for f in ['shot_spec.json','delivery_spec.json']:shutil.copyfile(f,p/f)
            (p/'build').mkdir()
            if k=='original':
                for t in json.load(open('delivery_spec.json'))['shots']:
                    if t.get('frames'):
                        q=Path(t['outputs'][0]);shutil.copytree(q,p/q)
            else:
                r=sp.check_output([sys.executable,'codezero_v6/verified_frames.py','restore',str(archive),sha],cwd=p,text=True)
                assert r.startswith('480 staged'),r
                d=json.loads(sp.check_output(cmd,cwd=p))
                n=sum(t.get('resumed',0) for t in d['tasks'].values())
                assert n==480 and sum(t.get('rendered',0) for t in d['tasks'].values())==0
                assert check(p)==check(Path('.'))
                Path('evidence/restore.json').write_text(json.dumps(dict(archive=sha,proof=check(p),tasks=d),indent=2))
                print('Restored and remuxed 480, exact hash',check(p)[out],flush=True)
        rows=[]
        for which in ('unchanged','caption_only'):
            row={'scenario':which,'trial':1}
            for mode in (list(roots) if which=='unchanged' else list(roots)[::-1]):
                p=roots[mode]
                if which=='caption_only':
                    c=p/'cfg/telugu.json';a=json.loads(c.read_text());a[0]=a[0].rstrip('.')+'…';c.write_text(json.dumps(a,ensure_ascii=False))
                argv=cmd if mode=='v6' else [sys.executable,'codezero_v6/full_compare.py','baseline']
                row[mode]=instrument(argv,p,mode,out,480)
            proof=check(roots['original'])
            assert proof==check(roots['v6'])
            assert (proof[out]==filehash(out))==(which=='unchanged')
            assert proof['build/dialogue.wav']==filehash('build/dialogue.wav')
            assert row['v6']['rendered']==0 and row['v6']['executed']==(0 if which=='unchanged' else 2)
            row['proof']=proof;rows.append(row)
            Path('evidence/full_trials.json').write_text(json.dumps(rows,indent=2))
            print(which,*[round(row[k]['wall_s'],3) for k in roots],flush=True)
if __name__=='__main__':
    if sys.argv[1:] == ['baseline']:baseline()
    else:main(*sys.argv[1:])
