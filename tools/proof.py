"""Assemble a review movie from a contiguous set of finished studio capture chunks.

This reads a capture folder without changing live receipts. Assembly starts and
ends on picture boundaries. Supply the matching project when making a proof of
an edited episode. Clean output paths only.
"""
import argparse, json, os, tempfile, shutil
from pathlib import Path
from render_studio import cached, identity, read, soundtrack, mux
from verify_movie import digest, save, verify
from check_tracks import check
from check_visibility import inspect
import re

def select(base, data, entry, offset, segment):
    """Accept only explicit edits whose encoding and frame range match."""
    folder = base
    if entry is not None:
        key = entry['recipe']
        if not isinstance(key, str) or not re.fullmatch('[a-f0-9]{64}', key):
            raise ValueError('Invalid source key')
        folder = base.parent / key
        source = read(folder/'recipe.json')
        if identity(source) != key:
            raise ValueError('Input recipe has changed')
        # HTML bundles can differ. The edit list author must review the shots.
        if {**source, 'html':data['html']} != data:
            raise ValueError('Incompatible encode, timebase or project')
    part = folder / f'part_{offset:07d}.mp4'
    meta = part.with_suffix('.json')
    if entry is not None and (entry['receipt'] != digest(meta) or entry['video'] != digest(part)):
        raise ValueError('Edited footage or receipt no longer matches the reviewed shot')
    rows = cached(part,segment)
    if not rows:
        raise ValueError('No valid receipt for '+part.name)
    return part,rows


def assemble(chunks, out, script, first=0, stop=None, edits=None):
    jobdata=read(chunks/'recipe.json')
    if identity(jobdata)!=chunks.name:raise ValueError('Recipe key mismatch')
    if edits and edits['base']!=chunks.name:raise ValueError('Wrong master recipe for these edits')
    sources={}
    job=dict(jobdata['job'])
    rate=job['fps']
    frames=range(job['start'],job['end'],48//rate)
    if stop is None:stop=len(frames)
    if not 0<=first<stop<=len(frames):raise ValueError('Proof is outside the source range')
    if first%jobdata['chunk'] or (stop!=len(frames) and stop%jobdata['chunk']):
        raise ValueError('Use capture chunk boundaries')
    target=out.with_suffix('.mp4')
    target.parent.mkdir(parents=True,exist_ok=True)
    for ext in ('.mp4','.contact.jpg','.qa.json','.tracks.json','.frames.json','.visibility.json'):
        if out.with_suffix(ext).exists():raise FileExistsError(out.with_suffix(ext))
    records,parts=[],[]
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        temp=Path(tmp)
        for i in range(first,stop,jobdata['chunk']):
            s=frames[i:i+jobdata['chunk']]
            entry=edits['picks'].get(str(i)) if edits else None
            path,part=select(chunks,jobdata,entry,i,s)
            sources[i]={'recipe':path.parent.name,'receipt':digest(path.with_suffix('.json')),'video':digest(path)}
            records.extend(part)
            dest=temp/path.name
            # FFmpeg's safe concat mode accepts only the local names.
            try:os.link(path,dest)
            except OSError:shutil.copyfile(path,dest)
            parts.append((dest,len(s)))
        job['start']=frames[first]
        job['end']=min(job['end'],frames[stop-1]+48//rate)
        opts=argparse.Namespace(voices=None,require_dialogue=job['episodeId']=='E001',audio='auto')
        sound,info=soundtrack(temp,job,script,opts)
        movie=mux(temp,parts,sound,job,len(records),False)
        report=verify(movie,out,len(records),rate,job['width'],job['height'],[r['stats']['shotId'] for r in records])
        report.update(job=job,sourceRecipe=jobdata,sourceReceipts=len(parts),pictureSources=sources,audio=info,
                      review_frame48=[r['frame48'] for r in records if r['stats'].get('warnings')])
        report['capture_duplicate_at']=[v['frame48'] for u,v in zip(records,records[1:]) if u['jpegSha256']==v['jpegSha256']]
        if report['capture_duplicate_at']:report['review'].append('capture_duplicate_at')
        if report['review_frame48']:report['review'].append('scene warnings')
        save(out.with_suffix('.frames.json'),records)
        visibility=inspect(movie,out.with_suffix('.frames.json'))
        save(out.with_suffix('.visibility.json'),visibility)
        if visibility['flagged_frames']:report['review'].append('visibility')
        save(out.with_suffix('.qa.json'),report)
        save(out.with_suffix('.tracks.json'),check(records))
        if not report['technical_pass']:raise ValueError(report['errors'])
        movie.replace(target)
    print('Saved',target,'from',len(parts),'validated chunks')

if __name__=='__main__':
    import subprocess as sp
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('chunks',type=Path)
    p.add_argument('out',type=Path,help='Name without extension')
    p.add_argument('--first',type=int,default=0,help='Zero-based picture number in the render')
    p.add_argument('--stop',type=int,help='Exclusive picture boundary')
    p.add_argument('--project',type=Path)
    p.add_argument('--edits',type=Path,help='Reviewed chunk choices with source and receipt hashes')
    a=p.parse_args()
    recipe=read(a.chunks/'recipe.json')
    project=read(a.project) if a.project else None
    if recipe['project']!=identity(project):raise ValueError('Use the matching project')
    ep=recipe['job']['episodeId']
    export="""import {base} from './studio/project.js';process.stdout.write(JSON.stringify(base(process.argv[1])));"""
    script=(project or {}).get('edits',{}).get(ep)
    if not script and ep!='SUN':
        script=json.loads(sp.check_output(['node','--input-type=module','-e',export,ep],cwd=Path(__file__).resolve().parents[1]))
    assemble(a.chunks,a.out,script,a.first,a.stop,read(a.edits) if a.edits else None)
