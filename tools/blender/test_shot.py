"""Integration regression for Node, the shared performance evaluator and Blender."""
from pathlib import Path
import json
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[2]


def run(*command,reject=None):
    proc=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=300)
    output=proc.stdout+proc.stderr
    if reject is None:
        if proc.returncode or 'WARN (bke.modifier)' in output:
            raise RuntimeError(output)
    elif not proc.returncode or reject not in output:
        raise RuntimeError('Wrong refusal. '+output)
    return output


def test():
    records=[]
    with tempfile.TemporaryDirectory(prefix='arkies-shot-') as work:
        root=Path(work)
        node=['node','tools/blender/shot.mjs']
        blender=['blender','-t','1','-b']
        build=blender+['--factory-startup','--python-exit-code','80','-P','tools/blender/open_cache.py','--']
        verify=['--python-exit-code','80','-P','tools/blender/verify.py']

        def export(tag,*arguments):
            output=root/tag
            run(*node,*arguments,'--out',output)
            run(*build,output)
            # Moving the entire folder tests that the scene remains portable.
            moved=output.rename(root/(tag+' moved'))
            reload=run(*blender,moved/'Shot.blend',*verify)
            row=json.loads(next(s.removeprefix('Shot validation ') for s in reload.splitlines()
                                if s.startswith('Shot validation ')))
            assert row['projections']>0 and row['joints']==94
            records.append(row)
            return moved

        full=export('E001_007','E001','7')
        assert records[0]['count']==54 and records[0]['actors']==['shiva','guru']
        run(*node,'E001','7','--out',full,reject='Output exists')
        run(*build,full,reject='Keep existing edits')
        run(*node,'E001','7','--frames','55','--out',root/'over',reject='inside one cut')
        run(*node,'E001','17','--out',root/'empty',reject='no cast')
        run(*node,'E002','1','--out',root/'script',reject='assigned shot')
        # Exercise two instances of one actor, per-slot names and a keyed lens.
        project=root/'edited.json'
        run('node','--input-type=module','-e',"""
            import fs from 'node:fs';
            import {fresh,base,key} from './studio/project.js';
            const p=fresh();p.active='PERF';
            const s=(p.edits.PERF=base('PERF')).cuts[4];
            key(s,'camera.fov',0,25,'linear');key(s,'camera.fov',7,45,'linear');
            s.actors[1].id='krishna';
            fs.writeFileSync(process.argv[1],JSON.stringify(p));
        """,project)
        edited=export('PERF_005','PERF','5','--project',project,'--offset','1','--frames','5')
        assert records[1]['actors']==['krishna','krishna']
        lens=[c[-1] for c in json.loads((edited/'camera.json').read_text())]
        assert len(lens)==5 and lens[0]<lens[-1]
        # Frame two of the exported shot should match a random-access bake.
        probe=root/'probe'
        run(*node,'E001','7','--offset','1','--frames','1','--out',probe)
        size=records[0]['vertices']*12
        with (full/'Shot.pc2').open('rb') as stream:
            stream.seek(32+size)
            assert stream.read(size)==(probe/'Shot.pc2').read_bytes()[32:]
    return {'node':run('node','-v').strip(),'reload':records,
            'checks':['two moved folders reloaded with relative PC2','edited project with repeated actor and lens keys',
                      'random-access PC2 sample matched full bake','existing cache folder protected',
                      'existing scene protected','cut overflow, empty cast and unassigned script rejected']}


if __name__=='__main__':
    print(json.dumps(test(),indent=2))
