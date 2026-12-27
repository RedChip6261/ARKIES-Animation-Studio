"""Optional small-screen review, directly from the six native frame ranges."""
from pathlib import Path
import sys, subprocess, json, tempfile
def spec():
    doc=json.loads(Path('shot_spec.json').read_text())
    t=doc['shots'][-1]
    assert t['id']=='encode' and t['outputs']==['build/review.mp4']
    t['id']='delivery'
    t['outputs']=['build/E002_V6_Review.mp4']
    t['inputs'].append('codezero_v6/finish.py')
    t['argv']=['python3','codezero_v6/finish.py','encode','{out}']
    Path('delivery_spec.json').write_text(json.dumps(doc,indent=2))
def encode(dst):
    cuts=json.loads(Path('cfg/edit.json').read_text())
    with tempfile.TemporaryDirectory(dir='build') as stage:
        folder=Path(stage)
        i=0
        for name,a,b in cuts:
            for j in range(a,b+1):
                q=Path('frames',name,f'{j:04d}.png').resolve(strict=True)
                (folder/f'{i:04d}.png').symlink_to(q)
                i+=1
        assert i==480
        style='Fontname=Noto Sans Telugu,Fontsize=12,PrimaryColour=&H00FFFFFF,OutlineColour=&H0013161C,BorderStyle=1,Outline=0.95,Shadow=0.3,MarginV=28,Alignment=2'
        # Mild edge-preserving grain cleanup before presentation scaling, then render glyphs.
        vf="format=yuv444p,removegrain=m0=1:m1=1:m2=1,hqdn3d=3:2:1.5:1,scale=540:960:flags=lanczos,setsar=1,subtitles=build/review.te.srt:fontsdir=cfg/fonts:force_style='"+style+"'"
        subprocess.run(['ffmpeg','-nostdin','-v','warning','-xerror','-framerate','24','-i',str(folder/'%04d.png'),'-i','build/dialogue.wav','-vf',vf,'-c:v','libx264','-threads','4','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-metadata','title=నల్ల దారం • E002 • V6 excerpt review',dst],check=True)
if __name__=='__main__':
    if sys.argv[1:] == ['spec']:spec()
    elif len(sys.argv)==3 and sys.argv[1]=='encode':encode(sys.argv[2])
    else:raise SystemExit('finish.py spec | finish.py encode <output.mp4>')
