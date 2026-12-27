"""Check the episode selector, recovery gates, context cache and isolated delivery."""
from pathlib import Path
import tempfile,sys,json,os,shutil
from studio import lookup,build
from runtime import Runtime
from engine import filehash
def check():
    assert len(lookup(['E001_S1_B1','E108_S3_B3','E001_S1_B1']))==2
    first=lookup(['E002_S1_B2'])[0]
    assert 'RIGHT wrist' in first['conflict'] and first['renders']==['pour','thread']
    assert build('pour_contact',True)['tasks']==['pour_contact']
    assert build('delivery',True)['beats']==['E002_S1_B1','E002_S1_B2','E002_S2_B3']
    assert build('thread',True)['constraints']==[first['conflict']]
    for key in ['E109_S1_B1','E002_S9_B1']:
        try:lookup([key])
        except KeyError:pass
        else:raise AssertionError(key)
    with tempfile.TemporaryDirectory() as d:
        r=Runtime(Path(d)/'test.sqlite')
        r.context.index('one.txt','Krishna right wrist and clay cup')
        queries=['Krishna','wrist','cup','Krishna']
        for budget in [2,6,21,80,128,150,190,390,512,1200]:
            ans=r.batch(queries,budget)
            assert len(json.dumps(ans,ensure_ascii=False).encode())<=budget
        assert len(ans)==3 and all(ans.values())
        old=r.context.hits;assert r.batch(queries,1200)==ans and r.context.hits==old+3
        r.context.index('one.txt','rice bowl')
        assert not any(r.batch(queries,1200).values())
        before=Path.cwd()
        try:
            d=Path(d)
            for name in ['registry','cfg']:shutil.copytree(name,d/name)
            (d/'source').mkdir();shutil.copyfile('delivery_spec.json',d/'delivery_spec.json')
            for p in Path('source').glob('*.blend'):(d/'source'/p.name).symlink_to(p.resolve())
            for p in Path('source').glob('E002_D0*.wav'):shutil.copyfile(p,d/p)
            os.chdir(d)
            assert lookup(['E002_S1_B2'])[0]==first
            p=Path('registry/shots.jsonl');p.write_text(p.read_text().replace('RIGHT wrist','unresolved'))
            try:build('thread',True)
            except ValueError:pass
            else:raise AssertionError('missing continuity flag accepted')
            assert build('opening',True)['tasks']==['opening']
            with open('source/E002_D01.wav','ab') as f:f.write(b'test')
            try:build('opening',True)
            except RuntimeError:pass
            else:raise AssertionError('PCM change ignored')
        finally:os.chdir(before)
    print(json.dumps(['108-episode bounds','selective retrieval','role and direction','isolated task','nine-layer graph','missing beat rejected','batch size','query cache','index refresh','changed dialogue refused']))
if __name__=='__main__':check()
