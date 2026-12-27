"""Play the final H.264/AAC cut to completion in a local headless player."""
from pathlib import Path
import subprocess as sp,sys,json,os,time
from engine import filehash
def play(p):
    env=dict(os.environ,SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='dummy')
    start=time.perf_counter()
    r=sp.run(['ffplay','-autoexit','-loglevel','error','-nostats','-threads','2',str(p)],timeout=48,text=True,capture_output=True,env=env)
    elapsed=time.perf_counter()-start
    assert r.returncode==0 and not r.stderr and 19.7<elapsed<35,(r.returncode,r.stderr,elapsed)
    proof=dict(file=p.name,sha256=filehash(p),player='ffplay • SDL dummy audio and video',elapsed_s=elapsed,exit=r.returncode,stderr=r.stderr)
    Path('evidence/playback.json').write_text(json.dumps(proof,indent=2));print(proof)
if __name__=='__main__':play(Path(sys.argv[1]))
