#!/usr/bin/env python3
"""Rebuild the character review frames in an isolated copy of the Sunforge viewer.

From Studio root, run python3 tools/capture_cast.py and then
bash tools/character_sheets.sh .cache/cast qa/cast
Dependencies match the baseline render. Set CHROME to a Chromium binary if needed.
Use --build-only to verify the temporary viewer without launching a browser.
"""
import argparse
import os
import subprocess
import tempfile
from pathlib import Path

# Extend the Sunforge stage for model studies only. Keep the production viewer on disk intact.
BUILD = r"""
import fs from 'node:fs';
import {build} from 'esbuild';
function instrument(contents) {
  function inject(key, value) {
    if (contents.split(key).length !== 2)
      throw Error("Review the cast camera adapter for src/look.js near " + key);
    contents = contents.replace(key, value);
  }
  inject("const k = driver.pose(f, options);", `
    const k = driver.pose(f, options);
    k.character=options.character||"krishna";
    k.thread=true;
    k.face=options.face;
    const scales=characterScale(k.character);
    figure.scale.set(...scales);`);
  inject("const { a, e, radial, dist, look } = direct(k, options);", `
    const { a, e, radial, dist, look } = direct(k, options);
    look.multiply(figure.scale);
    if(options.mode==="hand")look.copy(threadAnchor(k));`);
  inject("dist / (options.zoom || 1)", "dist * scales[1] / (options.zoom || 1)");
  return 'import {characterScale, threadAnchor} from "./cast.js";\n'+contents;
}
const bundle=await build({
  entryPoints:['src/main.js'],bundle:true,format:'iife',minify:true,write:false,
  loader:{'.woff2':'dataurl','.mp3':'dataurl'},
  plugins:[{name:'study', setup(context){
    context.onLoad({filter: /[\\/]src[\\/]look\.js$/}, ({path})=>({
      contents: instrument(fs.readFileSync(path,'utf8')), loader:'js'
    }));
  }}],
});
const html=fs.readFileSync('src/index.html','utf8')
  .replace('/*ENGINE*/',()=>bundle.outputFiles[0].text.replaceAll('</script','<\\/script'));
fs.writeFileSync(process.argv[2],html,{flag:'wx'});
"""

CAST = ('shiva', 'guru', 'boy', 'student', 'ila', 'tata', 'krishna')

def shots(actors):
    for actor in actors:
        for j, angle in enumerate((0, 40, 86, 180, 3, -40)):
            full = j < 4
            yield f'{actor}{j}', 40 if j == 5 else 38, {
                'mode': 'full' if full else 'close',
                'az': angle, 'el': 4, 'width': 380 if full else 520,
                'height': 760 if full else 462, 'effects': False,
                'zoom': 1.04 if full else 1.34, 'character': actor,
            }
    if 'krishna' in actors:
        for i, angle in enumerate((0, -40, -80)):
            yield f'knot{i}', 38, {
                'mode': 'hand', 'az': angle, 'el': 6, 'width': 380, 'height': 380,
                'effects': False, 'zoom': 2, 'character': 'krishna',
            }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, default=Path('.cache/cast'))
    p.add_argument('--actors', choices=CAST, nargs='+', default=CAST)
    p.add_argument('--build-only', action='store_true')
    args = p.parse_args()
    destination = args.out.resolve()
    views = list(shots(args.actors))
    cwd = Path.cwd()
    if os.getenv('CHROME') and Path(os.environ['CHROME']).is_file():
        os.environ['CHROME'] = str(Path(os.environ['CHROME']).resolve())
    with tempfile.TemporaryDirectory(prefix='sunforge-cast-') as tmp:
        viewer = Path(tmp) / 'Krishna_360.html'
        subprocess.run(['node', '--input-type=module', '-', viewer], input=BUILD, text=True, check=True)
        if args.build_only:
            print(f'Built {viewer.stat().st_size} bytes for {len(views)} views')
            return
        from shoot import run
        try:
            os.chdir(tmp)
            run(destination, views)
        finally:
            os.chdir(cwd)

if __name__ == '__main__':
    main()
