"""Read the released E001 camera takes and resume the same workprint."""
import argparse, json, os, subprocess, time
from pathlib import Path
import render_studio as render
from proof import assemble,select

ROOT=render.ROOT
REEL=ROOT/'production'/'resume'

def load_reel(folder,master):
    sheet=render.read(folder/'edits.json')
    if len(sheet['base'])!=64 or any(c not in '0123456789abcdef' for c in sheet['base']):
        raise ValueError('Invalid reel identifier')
    base=folder/'.chunks'/sheet['base']
    data=render.read(base/'recipe.json')
    if render.identity(data)!=base.name or data['job']['episodeId']!='E001':
        raise ValueError('This is not the released E001 recipe')
    if data['project']!=render.identity(None) or render.digest(master)!=data['html']:
        raise ValueError('Studio build has changed. Use a fresh render for edited projects.')
    if render.digest(Path(render.__file__))!=data['driver']:
        raise ValueError('Renderer has changed. Restore the original release or use a fresh render.')
    script=render.read(folder/'E001_audio.json')
    if sheet['script']!=render.identity(script):
        raise ValueError('The source mix timing has changed')
    return sheet,base,data,script

def missing(sheet,base,data,stop):
    job=data['job']
    frames=range(job['start'],job['end'],48//job['fps'])
    size=data['chunk']
    if not 0<stop<=len(frames) or (stop!=len(frames) and stop%size):
        raise ValueError('End on a whole chunk or the episode end')
    todo=[]
    for i in range(0,stop,size):
        group=frames[i:i+size]
        chosen=sheet['picks'].get(str(i))
        if chosen is not None:
            select(base,data,chosen,i,group)
        elif not render.cached(base/f'part_{i:07d}.mp4',group):
            todo.append((i,group))
    return todo

def fill(base,data,todo,master):
    from playwright.sync_api import sync_playwright
    job=data['job']
    version=subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0]
    if version!=data['ffmpeg']:
        raise ValueError('FFmpeg differs. Replay the excerpt with --proof or run a fresh job with render_studio.py.')
    started=time.monotonic()
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROME') or None,headless=True,args=render.LAUNCH)
        if b.version!=data['chromium']:
            raise ValueError('Chromium differs. Replay the excerpt with --proof or run a fresh job with render_studio.py.')
        errors=[]
        page=render.open_session(b,master,None,job['episodeId'],errors)
        render.clip(job.copy(),page.evaluate('()=>arkies.info()'),False)
        for number,(offset,segment) in enumerate(todo,1):
            render.capture(page,job,segment,base/f'part_{offset:07d}.mp4',errors,
                           argparse.Namespace(crf=data['crf'],preset=data['preset']))
            print(f'Captured {number}/{len(todo)} remaining parts in {time.monotonic()-started:.1f}s',flush=True)
        b.close()

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--reel',type=Path,default=REEL)
    cli.add_argument('--out',type=Path,default=ROOT/'renders'/'Nirbala',help='New output name without extension')
    cli.add_argument('--stop',type=int,help='Exclusive count of 24 fps pictures, multiple of 48')
    cli.add_argument('--proof',action='store_true',help='Local assembly only, up to the shipped review point')
    cli.add_argument('--check',action='store_true',help='Validate receipts and print missing picture count without rendering')
    args=cli.parse_args()
    master=ROOT/'ARKIES_Studio.html'
    sheet,base,data,script=load_reel(args.reel,master)
    job=data['job']
    total=len(range(job['start'],job['end'],48//job['fps']))
    stop=args.stop if args.stop is not None else sheet['proofStop'] if args.proof else total
    todo=missing(sheet,base,data,stop)
    print('Review range',stop,'pictures. Missing',sum(len(s) for _,s in todo),flush=True)
    if args.check:return
    if todo:
        if args.proof:raise ValueError('These pictures need a render. Remove --proof or reduce --stop.')
        fill(base,data,todo,master)
    assemble(base,args.out,script,0,stop,sheet)

if __name__=='__main__':main()
